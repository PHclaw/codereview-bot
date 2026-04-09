"""
CodeReview Bot — 审查引擎核心
"""
import asyncio
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

from config import settings
from llm import get_llm
from analyzers import get_analyzer_for_file


# ── SEVERITY 配置 ────────────────────────────────────────────────────────────
SEVERITY_SCORES = {"critical": 0, "high": 25, "medium": 50, "low": 75}
MIN_SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}


class ReviewEngine:
    def __init__(self):
        self.llm = get_llm()

    async def review_pr(self, repo: str, pr_number: int) -> dict:
        """对指定 PR 执行完整审查"""
        start = time.time()

        # 1. 获取 PR diff
        diff_content = await self._fetch_pr_diff(repo, pr_number)
        if not diff_content:
            return {"score": 100, "issues": [], "summary_md": "## ✅ 无变更可审查", "review_time": 0}

        # 2. 按文件分组 diff
        file_changes = self._parse_diff(diff_content)

        # 3. 静态分析
        static_issues = []
        if settings.ENABLE_STATIC_ANALYSIS:
            static_issues = await self._run_static_analysis(file_changes)

        # 4. LLM 审查
        llm_issues = []
        if settings.ENABLE_LLM_REVIEW and self.llm:
            llm_issues = await self._run_llm_review(file_changes)

        # 5. 合并、去重、过滤
        all_issues = self._merge_issues(static_issues, llm_issues)
        all_issues = self._filter_by_severity(all_issues)

        # 6. 评分
        score = self._calc_score(all_issues)

        # 7. 生成 Markdown 报告
        summary_md = self._render_report(pr_number, score, all_issues, time.time() - start)

        return {
            "score": score,
            "issues": all_issues,
            "summary_md": summary_md,
            "review_time": round(time.time() - start, 1),
        }

    # ── GitHub API ───────────────────────────────────────────────────────────

    async def _fetch_pr_diff(self, repo: str, pr_number: int) -> str:
        token = settings.GITHUB_TOKEN
        url = f"https://api.github.com/repos/{repo}/pulls/{pr_number}"
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3.diff",
            "User-Agent": "CodeReview-Bot/1.0",
        }
        if not token:
            return ""
        try:
            async with httpx.AsyncClient() as client:
                r = await client.get(url, headers=headers, timeout=30)
                if r.status_code == 200:
                    return r.text
        except Exception as e:
            print(f"[WARN] Failed to fetch diff: {e}")
        return ""

    # ── Diff 解析 ─────────────────────────────────────────────────────────────

    def _parse_diff(self, diff_text: str) -> list[dict]:
        """将 unified diff 文本解析为文件变更列表"""
        changes = []
        current_file = None
        current_hunks = []

        for line in diff_text.splitlines():
            if line.startswith("--- ") or line.startswith("+++ "):
                if current_file:
                    changes.append({
                        "path": current_file,
                        "hunks": current_hunks,
                        "lang": self._detect_lang(current_file),
                    })
                # 提取文件名: --- a/foo.py
                fname = line[4:].strip()
                if fname.startswith("a/") or fname.startswith("b/"):
                    fname = fname[2:]
                current_file = fname.replace("b/", "")
                current_hunks = []
            elif line.startswith("@@ "):
                # @@ -10,5 +12,7 @@ -> hunk info
                m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@(.*)", line)
                if m:
                    current_hunks.append({
                        "old_start": int(m.group(1)),
                        "new_start": int(m.group(2)),
                        "header": m.group(3) or "",
                    })
                    current_hunks[-1]["lines"] = []
            elif current_file and current_hunks:
                current_hunks[-1]["lines"].append(line)

        if current_file:
            changes.append({
                "path": current_file,
                "hunks": current_hunks,
                "lang": self._detect_lang(current_file),
            })
        return changes

    def _detect_lang(self, filepath: str) -> str:
        ext = Path(filepath).suffix.lower()
        mapping = {
            ".py": "python", ".js": "javascript", ".ts": "typescript",
            ".jsx": "javascript", ".tsx": "typescript", ".go": "go",
            ".rs": "rust", ".java": "java", ".rb": "ruby", ".php": "php",
            ".c": "c", ".cpp": "cpp", ".cc": "c", ".h": "c",
        }
        return mapping.get(ext, "unknown")

    # ── 静态分析 ──────────────────────────────────────────────────────────────

    async def _run_static_analysis(self, file_changes: list[dict]) -> list[dict]:
        issues = []
        for fc in file_changes:
            analyzer = get_analyzer_for_file(fc["path"], fc["lang"])
            if analyzer:
                all_lines = []
                for hunk in fc["hunks"]:
                    all_lines.extend(hunk.get("lines", []))
                found = analyzer.analyze(fc["path"], "\n".join(all_lines))
                issues.extend(found)
        return issues

    # ── LLM 审查 ─────────────────────────────────────────────────────────────

    async def _run_llm_review(self, file_changes: list[dict]) -> list[dict]:
        if not self.llm:
            return []

        prompt = self._build_llm_prompt(file_changes)
        try:
            response = await self.llm.review(prompt)
            return self._parse_llm_response(response)
        except Exception as e:
            print(f"[WARN] LLM review failed: {e}")
            return []

    def _build_llm_prompt(self, file_changes: list[dict]) -> str:
        files_block = ""
        for fc in file_changes:
            content = "\n".join(line for line in (h.get("lines", []) for h in fc["hunks"]) for line in line)
            files_block += f"\n\n=== {fc['path']} ===\n{content[:3000]}"
        return (
            "You are an expert code reviewer. Review the following code changes and identify:\n"
            "1. Security vulnerabilities (SQL injection, XSS, command injection, hardcoded secrets, insecure deserialization)\n"
            "2. Performance issues (N+1 queries, blocking operations, memory leaks)\n"
            "3. Code smells (unused imports, long functions, deep nesting)\n"
            "4. Logic bugs and potential crashes\n\n"
            f"Return a JSON array of issues. Each issue must have:\n"
            f"- severity: 'critical' | 'high' | 'medium' | 'low'\n"
            f"- category: 'security' | 'performance' | 'smell' | 'logic'\n"
            f"- file: relative file path\n"
            f"- line: approximate line number in new code (integer)\n"
            f"- title: short issue name\n"
            f"- description: 1-2 sentence explanation\n"
            f"- suggestion: how to fix\n\n"
            f"Code changes:{files_block}\n\n"
            f"JSON array (no markdown, just raw JSON):"
        )

    def _parse_llm_response(self, response: str) -> list[dict]:
        import json
        # 尝试提取 JSON 块
        m = re.search(r"\[[\s\S]*\]", response)
        if m:
            try:
                return json.loads(m.group())
            except Exception:
                pass
        return []

    # ── 合并 & 过滤 ───────────────────────────────────────────────────────────

    def _merge_issues(self, static: list[dict], llm: list[dict]) -> list[dict]:
        merged = {f"{i['file']}:{i['title'][:30]}": i for i in static}
        for item in llm:
            key = f"{item.get('file','')}:{item.get('title','')[:30]}"
            merged[key] = item
        return list(merged.values())

    def _filter_by_severity(self, issues: list[dict]) -> list[dict]:
        min_rank = MIN_SEVERITY_RANK.get(settings.MIN_SEVERITY, 3)
        return [i for i in issues if MIN_SEVERITY_RANK.get(i.get("severity", "low"), 3) <= min_rank]

    # ── 评分 ─────────────────────────────────────────────────────────────────

    def _calc_score(self, issues: list[dict]) -> int:
        score = 100
        for issue in issues:
            score -= SEVERITY_SCORES.get(issue.get("severity", "low"), 0)
        return max(0, score)

    # ── 报告渲染 ─────────────────────────────────────────────────────────────

    def _render_report(self, pr_number: int, score: int, issues: list[dict], elapsed: float) -> str:
        emoji = "🔴" if score < 40 else "🟡" if score < 70 else "🟢"
        by_sev = {}
        for i in issues:
            sev = i.get("severity", "low")
            by_sev.setdefault(sev, []).append(i)

        lines = [
            f"## {emoji} CodeReview Bot Report",
            f"**PR:** #{pr_number}  |  **评分:** {score}/100  |  **耗时:** {elapsed:.1f}s",
            "",
        ]

        for sev in ["critical", "high", "medium", "low"]:
            if sev not in by_sev:
                continue
            label = {"critical": "🔴 严重问题", "high": "🟠 高风险", "medium": "🟡 中等问题", "low": "⚪ 建议优化"}[sev]
            lines.append(f"\n### {label} ({len(by_sev[sev])})")
            for issue in by_sev[sev]:
                file = issue.get("file", "?")
                title = issue.get("title", "")
                desc = issue.get("description", "")
                suggestion = issue.get("suggestion", "")
                lines.append(f"\n**[{title.upper()}]** `{file}`")
                lines.append(f"{desc}")
                if suggestion:
                    lines.append(f"→ {suggestion}")

        lines.append(f"\n\n---\n*由 CodeReview Bot 自动生成*")
        return "\n".join(lines)
