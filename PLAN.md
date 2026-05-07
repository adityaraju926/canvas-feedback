# Canvas Feedback App — Project Plan

## Overview

A bare-bones Canvas LMS clone built in Streamlit. Students submit an assignment (written response, code, or both), the app auto-generates a rubric from the assignment prompt, scores the submission against each rubric component (1–5 strength rating, not binary), and returns TA-style feedback on the first attempt only. The second attempt is the real submission — no feedback, just confirmation.

No database, no login, no knowledge base — pure zero-shot LLM calls with the assignment prompt and submission passed directly in context.

---

## File Structure

```text
canvas-feedback/
├── app.py            # All Streamlit UI (4 screens + session state routing)
├── ai_feedback.py    # LLM calls: generate_rubric() + score_submission()
├── config.py         # Provider/model config — only file you change to swap models
├── requirements.txt  # streamlit, openai (SDK compatible with Groq, Ollama, Gemini)
```

---

## Screens (all in app.py)

1. **Assignment View** — displays the hardcoded prompt and attempt counter (Attempt 1 of 2 or Attempt 2 of 2)
2. **Submission Form** — tab switcher (Written Response / Code) + Submit button with spinner
3. **Feedback Results** — shown after Attempt 1 only; rubric table, overall score, TA summary, and a "Submit Final Attempt" button
4. **Submitted Confirmation** — shown after Attempt 2; simple confirmation screen, form locked, no further feedback

Navigation controlled by `st.session_state.page` ("assignment" → "submission" → "feedback" → "submitted").

---

## Attempt Logic

Students get exactly 2 attempts, tracked via `st.session_state.attempt` (starts at 1):

- **Attempt 1** — triggers AI feedback; student sees rubric breakdown and TA summary; must use the "Submit Final Attempt" button to proceed
- **Attempt 2** — the real submission; no AI call is made; student sees a confirmation screen only
- After Attempt 2 the form is locked and no further submissions are accepted

```text
Attempt 1 → AI feedback shown → student revises → Attempt 2 → confirmed, locked
```

---

## Submission Types

The submission form uses `st.tabs(["Written Response", "Code"])`:

- **Written Response tab** — `st.text_area` for prose answers
- **Code tab** — `st.text_area` with monospace styling and a language selector dropdown (Python, Java, C++, JavaScript, Other)

Both tabs are always visible; the student fills in whichever applies. On submit, both fields are bundled and passed to the AI as a single context. The LLM is told which parts are prose vs. code so it applies appropriate rubric criteria to each.

---

## Assignment (hardcoded in app.py)

The assignment prompt is hardcoded as a constant in `app.py`. The actual instructions are TBD and will be filled in before the demo. Placeholder:

```python
ASSIGNMENT_PROMPT = """
[Assignment instructions TBD]
"""
```

---

## AI System (ai_feedback.py)

Two zero-shot LLM calls — triggered on Attempt 1 only:

**Call 1 — `generate_rubric(prompt)`**

- Input: raw assignment prompt text
- LLM extracts rubric components from the instructions, tagging each as `"written"` or `"code"`
- Returns:

```python
[{"component": str, "description": str, "type": "written" | "code"}, ...]
```

**Call 2 — `score_submission(prompt, rubric, submission)`**

- `submission` is a dict: `{"written": str, "code": str, "language": str}`
- LLM scores each component 1–5 with a short comment; code components judged on correctness, base case handling, clarity, and style; written components on explanation quality
- Returns:

```python
{
  "rubric_scores": [{"component": str, "rating": int, "comment": str, "type": str}, ...],
  "overall_score": float,  # 1.0–5.0
  "summary": str           # encouraging, specific, TA-style paragraph
}
```

No AI calls are made on Attempt 2.

---

## Provider Config (config.py)

Model is not locked in. Swap provider by changing three lines:

```python
# Groq (free tier) — default
LLM_BASE_URL = "https://api.groq.com/openai/v1"
LLM_MODEL    = "llama3-8b-8192"
LLM_API_KEY  = os.getenv("GROQ_API_KEY", "")

# Ollama (local, fully free) — uncomment to switch
# LLM_BASE_URL = "http://localhost:11434/v1"
# LLM_MODEL    = "llama3"
# LLM_API_KEY  = "ollama"
```

The `openai` Python SDK works with all of these — no other dependency needed.

---

## Dependencies

```text
streamlit
openai
```

---

## Free Provider Options

| Provider      | Free Tier            | Notes                                          |
| ------------- | -------------------- | ---------------------------------------------- |
| Groq          | Yes — fast, generous | Needs `GROQ_API_KEY` env var                   |
| Ollama        | Yes — fully local    | No API key, must install Ollama locally        |
| Google Gemini | Yes — free tier      | Needs `GEMINI_API_KEY`, OpenAI-compat endpoint |