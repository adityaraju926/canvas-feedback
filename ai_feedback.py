import json
import requests
from config import API_BASE, API_KEY, MODEL


def _chat(messages: list[dict], temperature: float = 0.2) -> str:
    response = requests.post(
        f"{API_BASE}/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        json={"model": MODEL, "messages": messages, "temperature": temperature},
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()


def generate_rubric(assignment_prompt: str) -> list[dict]:
    system = (
        "You are a teaching assistant. Given an assignment prompt, extract a grading rubric. "
        "Identify each distinct requirement or criterion in the prompt. "
        "For each, output a JSON object with keys: "
        "\"component\" (short name), \"description\" (what is expected), "
        "and \"type\" (either \"written\" or \"code\"). "
        "Return ONLY a JSON array of these objects — no explanation, no markdown."
    )
    raw = _chat([
        {"role": "system", "content": system},
        {"role": "user", "content": f"Assignment prompt:\n\n{assignment_prompt}"},
    ], temperature=0.2)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        start, end = raw.find("["), raw.rfind("]")
        if start != -1 and end != -1:
            return json.loads(raw[start : end + 1])
        return [{"component": "General", "description": "Overall quality", "type": "written"}]


def score_submission(
    assignment_prompt: str,
    rubric: list[dict],
    submission: dict,  # {"written": str, "code": str, "language": str}
) -> dict:
    rubric_text = "\n".join(
        f"- [{r['type'].upper()}] {r['component']}: {r['description']}" for r in rubric
    )
    submission_text = ""
    if submission.get("written", "").strip():
        submission_text += f"=== Written Response ===\n{submission['written']}\n\n"
    if submission.get("code", "").strip():
        lang = submission.get("language", "")
        submission_text += f"=== Code ({lang}) ===\n{submission['code']}\n"

    system = (
        "You are a helpful TA grading a first-attempt submission. "
        "Score each rubric component on a 1–5 scale (1=missing, 3=partial, 5=excellent). "
        "For each component write a short, specific comment pointing the student in the right direction — "
        "do not give away the answer. "
        "For 'code' components judge correctness, base case handling, clarity, and style. "
        "For 'written' components judge explanation quality and accuracy. "
        "Also provide an overall_score (float, 1.0–5.0, weighted average) and a summary paragraph "
        "in encouraging TA voice. "
        "Return ONLY a JSON object with this exact shape:\n"
        "{\n"
        "  \"rubric_scores\": [{\"component\": str, \"rating\": int, \"comment\": str, \"type\": str}],\n"
        "  \"overall_score\": float,\n"
        "  \"summary\": str\n"
        "}\n"
        "No markdown, no explanation outside the JSON."
    )
    user_msg = (
        f"Assignment prompt:\n{assignment_prompt}\n\n"
        f"Rubric:\n{rubric_text}\n\n"
        f"Student submission:\n{submission_text}"
    )
    raw = _chat([
        {"role": "system", "content": system},
        {"role": "user", "content": user_msg},
    ], temperature=0.3)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        start, end = raw.find("{"), raw.rfind("}")
        if start != -1 and end != -1:
            return json.loads(raw[start : end + 1])
        return {
            "rubric_scores": [],
            "overall_score": 0.0,
            "summary": "Unable to parse feedback. Please try again.",
        }