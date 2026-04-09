"""Analyzers 鈥?鍚勮瑷€闈欐€佸垎鏋愬櫒"""
from pathlib import Path


def get_analyzer_for_file(filepath: str, lang: str):
    if lang == "python":
        from analyzers.python_analyzer import PythonAnalyzer
        return PythonAnalyzer()
    elif lang in ("javascript", "typescript"):
        from analyzers.js_analyzer import JSAnalyzer
        return JSAnalyzer()
    elif lang == "go":
        from analyzers.go_analyzer import GoAnalyzer
        return GoAnalyzer()
    return None
