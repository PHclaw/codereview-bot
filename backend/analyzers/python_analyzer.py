"""Python 闈欐€佸垎鏋愬櫒"""
import re


class PythonAnalyzer:
    RULES = [
        # SQL 娉ㄥ叆
        {"severity": "critical", "category": "security", "pattern": r'f["\']SELECT.*?\{.*?\}|f["\']INSERT.*?\{.*?\}|f["\']UPDATE.*?\{.*?\}|f["\']DELETE.*?\{.*?\}', "title": "SQL娉ㄥ叆椋庨櫓", "desc": "f-string 鐩存帴鎷兼帴 SQL锛岀枒浼?SQL 娉ㄥ叆", "suggestion": "浣跨敤鍙傛暟鍖栨煡璇?},
        # 纭紪鐮佸瘑閽?        {"severity": "critical", "category": "security", "pattern": r'["\']sk[-_][a-zA-Z0-9]{20,}["\']|["\']AKIA[A-Z0-9]{16}["\']|password\s*=\s*["\'][^"\']{8,}["\']', "title": "纭紪鐮佸瘑閽?, "desc": "鍙戠幇鐤戜技瀵嗛挜鎴栧瘑鐮?, "suggestion": "浣跨敤鐜鍙橀噺鎴?.env 鏂囦欢"},
        # eval/exec
        {"severity": "high", "category": "security", "pattern": r'\beval\s*\(|\bexec\s*\(', "title": "鍔ㄦ€佷唬鐮佹墽琛?, "desc": "浣跨敤 eval/exec 鍙兘瀵艰嚧浠ｇ爜娉ㄥ叆", "suggestion": "閬垮厤浣跨敤 eval/exec锛屼娇鐢?AST 瑙ｆ瀽鎴栧畨鍏ㄦ矙绠?},
        # pickle
        {"severity": "high", "category": "security", "pattern": r'\bpickle\.loads?\(', "title": "涓嶅畨鍏ㄥ弽搴忓垪鍖?, "desc": "pickle 鍙嶅簭鍒楀寲鍙兘鎵ц浠绘剰浠ｇ爜", "suggestion": "浣跨敤 json 鎴栬嚜瀹氫箟瀹夊叏搴忓垪鍖?},
        # subprocess
        {"severity": "high", "category": "security", "pattern": r'subprocess\.(run|call|Popen|check_output)\([^)]*\+', "title": "鍛戒护娉ㄥ叆椋庨櫓", "desc": "subprocess 浣跨敤 + 鎷兼帴澶栭儴杈撳叆", "suggestion": "浣跨敤鍒楄〃鍙傛暟锛岄伩鍏?shell=True"},
        # print 瀵嗙爜/瀵嗛挜
        {"severity": "medium", "category": "security", "pattern": r'print\s*\(\s*["\'].*?(password|secret|token|api_key|apikey).*?["\']', "title": "鏃ュ織娉勯湶鏁忔劅淇℃伅", "desc": "print 璇彞杈撳嚭鏁忔劅淇℃伅", "suggestion": "绉婚櫎鎴栦娇鐢ㄥ畨鍏ㄧ殑鏃ュ織妗嗘灦"},
        # TODO/FIXME
        {"severity": "low", "category": "smell", "pattern": r'#\s*(TODO|FIXME|HACK|XXX):', "title": "鏈畬鎴愪唬鐮佹爣璁?, "desc": "浠ｇ爜涓瓨鍦?TODO 娉ㄩ噴", "suggestion": "澶勭悊鎴栬褰曞埌 Issue 绯荤粺"},
        # 杩囬暱鍑芥暟 (> 50琛?
        {"severity": "medium", "category": "smell", "pattern": r'def\s+\w+\([^)]*\):[^{]*(?:\n(?:    .*)?){50,}', "title": "鍑芥暟杩囬暱", "desc": "鍑芥暟浠ｇ爜瓒呰繃 50 琛?, "suggestion": "鎷嗗垎涓哄涓皬鍑芥暟锛屽崟涓€鑱岃矗"},
        # except pass
        {"severity": "low", "category": "smell", "pattern": r'except.*?:\s*\n\s*pass', "title": "瑁?except pass", "desc": "绌哄紓甯稿鐞嗕細闈欓粯鍚炴帀閿欒", "suggestion": "璁板綍鏃ュ織鎴栭噸鏂版姏鍑哄紓甯?},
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
