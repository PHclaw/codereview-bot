"""
CodeReview Bot - FastAPI Backend
"""
import asyncio
import os
import hmac
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from config import settings
from review import ReviewEngine
from db import db

# 加载 .env
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

app = FastAPI(title="CodeReview Bot", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = ReviewEngine()
SALT = settings.GITHUB_WEBHOOK_SECRET


# ── Webhook ────────────────────────────────────────────────────────────────

@app.post("/webhook/github")
async def github_webhook(request: Request, x_hub_signature_256: str = None, x_github_event: str = Header(None)):
    """GitHub Webhook 入口，验证签名后分发给审查引擎"""
    if x_github_event != "pull_request":
        return JSONResponse({"status": "ignored", "reason": f"event={x_github_event}"})

    payload = await request.json()
    action = payload.get("action", "")
    pr = payload.get("pull_request", {})
    repo = payload.get("repository", {})
    repo_name = repo.get("full_name", "")
    pr_number = pr.get("number", 0)
    pr_title = pr.get("title", "")
    pr_body = pr.get("body", "") or ""
    sender_login = payload.get("sender", {}).get("login", "")

    # 签名验证（如果配置了 secret）
    if SALT and x_hub_signature_256:
        body = await request.body()
        sig = "sha256=" + hmac.new(SALT.encode(), body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, x_hub_signature_256):
            raise HTTPException(status_code=403, detail="Invalid signature")

    # 只在 open / synchronize 时触发
    if action not in ("opened", "synchronize", "reopened"):
        return JSONResponse({"status": "ignored", "reason": f"action={action}"})

    # 异步执行审查
    asyncio.create_task(_run_review(repo_name, pr_number, pr_title, pr_body, sender_login))

    return JSONResponse({"status": "queued", "pr": pr_number, "repo": repo_name})


async def _run_review(repo_name: str, pr_number: int, pr_title: str, pr_body: str, sender_login: str):
    """后台执行审查并评论到 GitHub"""
    try:
        result = await engine.review_pr(repo_name, pr_number)
        # 写库
        db.save_review({
            "repo": repo_name,
            "pr_number": pr_number,
            "pr_title": pr_title,
            "sender": sender_login,
            "score": result["score"],
            "summary_md": result["summary_md"],
            "issues_json": json.dumps(result["issues"], ensure_ascii=False),
            "reviewed_at": datetime.now(timezone.utc).isoformat(),
        })
        # 评论到 GitHub
        await _post_review_comment(repo_name, pr_number, result["summary_md"])
    except Exception as e:
        print(f"[ERROR] Review failed for {repo_name}#{pr_number}: {e}")


async def _post_review_comment(repo_name: str, pr_number: int, comment: str):
    """将审查报告以 PR 评论形式发到 GitHub"""
    token = settings.GITHUB_TOKEN
    if not token:
        print("[WARN] GITHUB_TOKEN not set, skipping comment post")
        return

    url = f"https://api.github.com/repos/{repo_name}/issues/{pr_number}/comments"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "CodeReview-Bot/1.0",
    }
    async with httpx.AsyncClient() as client:
        await client.post(url, headers=headers, json={"body": comment}, timeout=30)


# ── API ──────────────────────────────────────────────────────────────────────

@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


@app.get("/api/reviews")
async def list_reviews(limit: int = 20, offset: int = 0):
    rows = db.get_reviews(limit=limit, offset=offset)
    return {"total": rows[0]["total"] if rows else 0, "reviews": rows}


@app.get("/api/reviews/{review_id}")
async def get_review(review_id: int):
    row = db.get_review_by_id(review_id)
    if not row:
        raise HTTPException(status_code=404, detail="Review not found")
    row["issues"] = json.loads(row.get("issues_json", "[]"))
    return row


@app.get("/api/stats")
async def get_stats():
    return db.get_stats()


@app.post("/api/review/manual")
async def manual_review(payload: dict):
    """手动触发审查（不依赖 Webhook）"""
    repo = payload.get("repo")
    pr_number = payload.get("pr_number")
    if not repo or not pr_number:
        raise HTTPException(status_code=400, detail="repo and pr_number required")

    result = await engine.review_pr(repo, pr_number)
    db.save_review({
        "repo": repo,
        "pr_number": pr_number,
        "pr_title": payload.get("title", ""),
        "sender": payload.get("sender", "manual"),
        "score": result["score"],
        "summary_md": result["summary_md"],
        "issues_json": json.dumps(result["issues"], ensure_ascii=False),
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
    })
    return result


# ── Start ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
