import json
import os
import re
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='.')
CORS(app)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def heuristic_review(code: str) -> dict:
    findings = []
    if re.search(r"innerHTML|document\.write|eval\(", code, re.I):
        findings.append({
            "role": "security",
            "judge": "Security Judge",
            "severity": "Critical",
            "line": 1,
            "msg": "Potentially unsafe DOM or code execution sink (innerHTML/eval/document.write) detected."
        })
    if re.search(r"SELECT\s+.*(\+|\$\{)", code, re.I):
        findings.append({
            "role": "security",
            "judge": "Security Judge",
            "severity": "Critical",
            "line": 1,
            "msg": "Possible SQL injection via string concatenation or template interpolation."
        })
    if re.search(r"sk-|api[_-]?key\s*=\s*['\"]", code, re.I):
        findings.append({
            "role": "security",
            "judge": "Security Judge",
            "severity": "Critical",
            "line": 1,
            "msg": "Hardcoded API key or secret detected in source code."
        })
    if re.search(r"for\s*\(.*for\s*\(", code, re.S):
        findings.append({
            "role": "performance",
            "judge": "Performance Judge",
            "severity": "High",
            "line": 1,
            "msg": "Nested loops detected — review time complexity for large inputs."
        })
    if re.search(r"console\.log\(", code, re.I):
        findings.append({
            "role": "ux",
            "judge": "UX Judge",
            "severity": "Low",
            "line": 1,
            "msg": "Remove debug console.log statements before shipping to production."
        })

    if not findings:
        findings.append({
            "role": "ux",
            "judge": "UX Judge",
            "severity": "Low",
            "line": 1,
            "msg": "No obvious high-risk anti-patterns found by the baseline heuristic engine."
        })

    critical = sum(1 for f in findings if f["severity"] == "Critical")
    high = sum(1 for f in findings if f["severity"] == "High")
    other = len(findings) - critical - high
    score = max(15, 96 - critical * 28 - high * 14 - other * 4)
    grade = (
        "A — Approved" if score >= 85
        else "B — Minor Fixes" if score >= 65
        else "C — Caution" if score >= 45
        else "D — Blocked"
    )
    return {
        "score": score,
        "grade": grade,
        "summary": (
            "Code passed baseline heuristic checks cleanly."
            if len(findings) == 1 and findings[0]["severity"] == "Low"
            else f"Detected {len(findings)} finding(s). Address critical security and performance issues before merging."
        ),
        "findings": findings,
        "patched": code,
        "engine": "heuristic"
    }


def gemini_review(code: str) -> dict:
    from google import genai
    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = f"""You are CommitCourt, a 3-judge AI code review courtroom (Security Judge, Performance Judge, UX Judge).
Analyze the following code and return ONLY valid JSON with this exact schema:
{{
  "score": integer 0-100,
  "grade": "A — Approved | B — Minor Fixes | C — Caution | D — Blocked",
  "summary": "1-2 sentence verdict",
  "findings": [
    {{"role": "security|performance|ux", "judge": "Security Judge|Performance Judge|UX Judge", "severity": "Critical|High|Medium|Low", "line": integer, "msg": "concise finding"}}
  ],
  "patched": "complete improved code string"
}}

Code to review:
```
{code}
```"""
    resp = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
    raw = resp.text.strip()
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.I)
    data = json.loads(raw)
    data["engine"] = "gemini"
    return data


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "gemini_configured": bool(GEMINI_API_KEY),
        "model": GEMINI_MODEL if GEMINI_API_KEY else "heuristic"
    })


@app.route("/api/review", methods=["POST"])
def review():
    payload = request.get_json(silent=True) or {}
    code = (payload.get("code") or "").strip()
    if not code:
        return jsonify({"error": "No code provided"}), 400

    if GEMINI_API_KEY:
        try:
            return jsonify(gemini_review(code))
        except Exception as exc:
            result = heuristic_review(code)
            result["fallback_reason"] = str(exc)
            return jsonify(result)

    return jsonify(heuristic_review(code))


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
