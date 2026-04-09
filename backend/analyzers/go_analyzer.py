"""Go 闈欐€佸垎鏋愬櫒"""
import re


class GoAnalyzer:
    RULES = [
        {"severity": "critical", "category": "security", "pattern": r'Sprintf\s*\(\s*["\'].*?\%s.*?["\']\s*,\s*(?:req\.|request\.|input\.)', "title": "SQL娉ㄥ叆椋庨櫓", "desc": "fmt.Sprintf 鐩存帴鎷兼帴 SQL", "suggestion": "浣跨敤鍙傛暟鍖栨煡璇?},
        {"severity": "critical", "category": "security", "pattern": r'os\.Getenv\s*\(\s*["\']SKIP_AUTH["\']\s*\)', "title": "璁よ瘉缁曡繃", "desc": "鍙戠幇璺宠繃璁よ瘉鐨勭幆澧冨彉閲?, "suggestion": "绉婚櫎娴嬭瘯鐢ㄧ粫杩囦唬鐮?},
        {"severity": "high", "category": "security", "pattern": r'panic\s*\(', "title": "杩囧害浣跨敤 panic", "desc": "panic 浼氬鑷?goroutine 宕╂簝", "suggestion": "浣跨敤 error 杩斿洖鍊煎鐞?},
        {"severity": "high", "category": "security", "pattern": r'github\.com/(?:mattn|user)/go-\w+|golang\.org/x/crypto', "title": "鍙枒渚濊禆", "desc": "浣跨敤浜嗗彲鑳戒笉瀹夊叏鐨勭涓夋柟搴?, "suggestion": "妫€鏌ヤ緷璧栧畨鍏ㄦ€?},
        {"severity": "medium", "category": "performance", "pattern": r'for\s+range\s+\w+\s*\{\s*.*?append\s*\(', "title": "N+1 杩藉姞妯″紡", "desc": "鍦ㄥ惊鐜唴 append 鍒?slice 鍙兘閫犳垚鎬ц兘闂", "suggestion": "棰勪及瀹归噺锛屼娇鐢?make 棰勫垎閰?},
        {"severity": "low", "category": "smell", "pattern": r'//\s*(TODO|FIXME|HACK):', "title": "鏈畬鎴愪唬鐮?, "desc": "浠ｇ爜涓瓨鍦?TODO", "suggestion": "澶勭悊鎴栬褰?},
    ]

    def analyze(self, filepath: str, content: str) -> list[dict]:
        issues = []
        for rule in self.RULES:
            for m in re.finditer(rule["pattern"], content, re.IGNORECASE):
                issues.append({
                    "severity": rule["severity"],
                    "category": rule["category"],
                    "file": filepath,
                    "line": content[:m.start()].count("\n") + 1,
                    "title": rule["title"],
                    "description": rule["desc"],
                    "suggestion": rule["suggestion"],
                })
        return issues
