"""JS/TS 闈欐€佸垎鏋愬櫒"""
import re


class JSAnalyzer:
    RULES = [
        {"severity": "critical", "category": "security", "pattern": r'`.*\$\{.*\}.*SELECT.*`|`.*\$\{.*\}.*INSERT.*`', "title": "SQL娉ㄥ叆椋庨櫓", "desc": "妯℃澘瀛楃涓叉嫾鎺?SQL锛岀枒浼兼敞鍏?, "suggestion": "浣跨敤鍙傛暟鍖栨煡璇?},
        {"severity": "critical", "category": "security", "pattern": r'(?:api[_-]?key|apikey|secret|token|password)\s*[=:]\s*["\'][a-zA-Z0-9_\-]{16,}["\']', "title": "纭紪鐮佸瘑閽?, "desc": "浠ｇ爜涓‖缂栫爜浜嗘晱鎰熶俊鎭?, "suggestion": "浣跨敤鐜鍙橀噺"},
        {"severity": "high", "category": "security", "pattern": r'innerHTML\s*=', "title": "XSS 椋庨櫓", "desc": "鐩存帴璧嬪€?innerHTML 鍙兘瀵艰嚧 XSS", "suggestion": "浣跨敤 textContent 鎴?DOMPurify 娑堟瘨"},
        {"severity": "high", "category": "security", "pattern": r'eval\s*\(', "title": "鍔ㄦ€佷唬鐮佹墽琛?, "desc": "浣跨敤 eval 鍙兘瀵艰嚧浠ｇ爜娉ㄥ叆", "suggestion": "閬垮厤浣跨敤 eval"},
        {"severity": "high", "category": "security", "pattern": r'JSON\.parse\s*\(\s*(?:req|request|body|input|data)', "title": "涓嶅畨鍏ㄧ殑 JSON 瑙ｆ瀽", "desc": "鐩存帴瑙ｆ瀽涓嶅彲淇¤緭鍏ョ殑 JSON", "suggestion": "娣诲姞 try-catch 鍜岃緭鍏ラ獙璇?},
        {"severity": "high", "category": "security", "pattern": r'dangerouslySetInnerHTML', "title": "鍗遍櫓鐨?HTML 娉ㄥ叆", "desc": "浣跨敤 dangerouslySetInnerHTML 鏈?XSS 椋庨櫓", "suggestion": "浣跨敤 DOMPurify 娑堟瘨鍚庡啀鎻掑叆"},
        {"severity": "medium", "category": "performance", "pattern": r'for\s*\(.*?\.forEach\(|for\s*\(.*?\.map\(', "title": "宓屽寰幆浼樺寲", "desc": "寰幆鍐呰皟鐢?forEach/map 鍙兘褰卞搷鎬ц兘", "suggestion": "鑰冭檻浣跨敤 flatMap 鎴栧叾浠栨暟鎹粨鏋?},
        {"severity": "low", "category": "smell", "pattern": r'//\s*(TODO|FIXME|HACK):', "title": "鏈畬鎴愪唬鐮?, "desc": "浠ｇ爜涓瓨鍦?TODO 娉ㄩ噴", "suggestion": "澶勭悊鎴栬褰曞埌 Issue 绯荤粺"},
        {"severity": "low", "category": "smell", "pattern": r'console\.log\s*\(', "title": "璋冭瘯鏃ュ織鏈竻鐞?, "desc": "鐢熶骇浠ｇ爜涓瓨鍦?console.log", "suggestion": "绉婚櫎鎴栦娇鐢ㄦ棩蹇楁鏋?},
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
