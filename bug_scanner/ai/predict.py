import re
import hashlib
import time

def analyze_code(code: str):
    code = code or ""
    lines = code.splitlines()

    findings = []
    for i, line in enumerate(lines, start=1):
        if "eval(" in line:
            findings.append({
                "type": "Security",
                "line": i,
                "description": "Avoid eval(); it can execute arbitrary code."
            })
        if "os.system" in line:
            findings.append({
                "type": "Security",
                "line": i,
                "description": "Avoid os.system(); it allows command injection."
            })
        if "exec(" in line:
            findings.append({
                "type": "Security",
                "line": i,
                "description": "Avoid exec(); arbitrary code execution."
            })

    complexity = sum(1 for l in lines if any(k in l for k in ["if", "for", "while"]))
    security_score = max(0, 100 - len(findings) * 25)

    report = {
        "reportId": f"R-{hash(code) & 0xfffffff}",
        "status": "Completed" if findings else "Clean",
        "metrics": {
            "lines": len(lines),
            "complexity": complexity,
            "securityScore": f"{security_score}%",
            "predictedBugType": "Security" if findings else "None",
            "predictedSeverity": "High" if findings else "None"
        },
        "findings": findings
    }

    return report
