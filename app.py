import streamlit as st
from ai_feedback import generate_rubric, score_submission

# ── Assignment (TBD: replace with real instructions before demo) ──────────────
ASSIGNMENT_PROMPT = """
[Assignment instructions TBD]
"""

ASSIGNMENT_TITLE = "Assignment 1"
COURSE_NAME = "CS 101 — Introduction to Computer Science"
DUE_DATE = "TBD"

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="Canvas", layout="centered")

# ── Canvas-style CSS ──────────────────────────────────────────────────────────
st.markdown("""
<style>
  [data-testid="stAppViewContainer"] { background: #f5f5f5; }
  .canvas-nav {
    background: #E66000; color: white; padding: 12px 24px;
    font-size: 1.3rem; font-weight: bold; margin-bottom: 24px;
    border-radius: 4px;
  }
  .canvas-card {
    background: white; border-radius: 6px; padding: 24px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.12); margin-bottom: 16px;
  }
  .attempt-badge {
    display: inline-block; background: #E66000; color: white;
    padding: 2px 10px; border-radius: 12px; font-size: 0.82rem;
    font-weight: bold; margin-bottom: 12px;
  }
  .rating-bar-bg {
    background: #e0e0e0; border-radius: 4px; height: 10px; width: 100%;
  }
  .rating-bar-fill {
    background: #E66000; border-radius: 4px; height: 10px;
  }
</style>
""", unsafe_allow_html=True)

# ── Session state defaults ────────────────────────────────────────────────────
def init_state():
    defaults = {
        "page": "assignment",
        "attempt": 1,
        "written": "",
        "code": "",
        "language": "Python",
        "rubric": None,
        "feedback": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ── Nav bar ───────────────────────────────────────────────────────────────────
st.markdown(f'<div class="canvas-nav">Canvas — {COURSE_NAME}</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# SCREEN 1: Assignment View
# ─────────────────────────────────────────────────────────────────────────────
if st.session_state.page == "assignment":
    st.markdown(f'<div class="canvas-card">'
                f'<h2>{ASSIGNMENT_TITLE}</h2>'
                f'<p style="color:#666">Due: {DUE_DATE}</p>'
                f'<span class="attempt-badge">Attempt {st.session_state.attempt} of 2</span>'
                f'<hr>'
                f'<pre style="white-space:pre-wrap;font-family:inherit">{ASSIGNMENT_PROMPT.strip()}</pre>'
                f'</div>', unsafe_allow_html=True)

    if st.session_state.attempt <= 2:
        if st.button("Start Submission", type="primary"):
            st.session_state.page = "submission"
            st.rerun()
    else:
        st.info("You have used all attempts for this assignment.")

# ─────────────────────────────────────────────────────────────────────────────
# SCREEN 2: Submission Form
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "submission":
    st.markdown(f'<span class="attempt-badge">Attempt {st.session_state.attempt} of 2</span>',
                unsafe_allow_html=True)
    st.subheader("Your Submission")

    written_tab, code_tab = st.tabs(["Written Response", "Code"])

    with written_tab:
        written = st.text_area(
            "Written response",
            value=st.session_state.written,
            height=220,
            placeholder="Type your written response here...",
            label_visibility="collapsed",
        )

    with code_tab:
        language = st.selectbox(
            "Language",
            ["Python", "Java", "C++", "JavaScript", "Other"],
            index=["Python", "Java", "C++", "JavaScript", "Other"].index(
                st.session_state.language
            ),
        )
        code = st.text_area(
            "Code",
            value=st.session_state.code,
            height=220,
            placeholder="Paste or type your code here...",
            label_visibility="collapsed",
        )

    col1, col2 = st.columns([1, 5])
    with col1:
        submit = st.button("Submit", type="primary")
    with col2:
        if st.button("Back"):
            st.session_state.page = "assignment"
            st.rerun()

    if submit:
        st.session_state.written = written
        st.session_state.code = code
        st.session_state.language = language

        if not written.strip() and not code.strip():
            st.warning("Please enter a written response or code before submitting.")
        elif st.session_state.attempt == 1:
            with st.spinner("Generating rubric and feedback..."):
                rubric = generate_rubric(ASSIGNMENT_PROMPT)
                submission = {"written": written, "code": code, "language": language}
                feedback = score_submission(ASSIGNMENT_PROMPT, rubric, submission)
            st.session_state.rubric = rubric
            st.session_state.feedback = feedback
            st.session_state.page = "feedback"
            st.rerun()
        else:
            # Attempt 2 — real submission, no AI call
            st.session_state.page = "submitted"
            st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# SCREEN 3: Feedback (Attempt 1 only)
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "feedback":
    feedback = st.session_state.feedback
    rubric_scores = feedback.get("rubric_scores", [])
    overall = feedback.get("overall_score", 0)
    summary = feedback.get("summary", "")

    st.markdown(f'<span class="attempt-badge">Attempt 1 Feedback</span>', unsafe_allow_html=True)
    st.subheader("Rubric Breakdown")

    overall_pct = (overall - 1) / 4  # convert 1–5 to 0–1
    st.markdown(f"**Overall Score: {overall:.1f} / 5.0**")
    st.progress(overall_pct)
    st.markdown("---")

    for row in rubric_scores:
        rating = row.get("rating", 0)
        pct = (rating - 1) / 4
        tag = "Code" if row.get("type") == "code" else "Written"
        st.markdown(f"**{row['component']}** &nbsp; `{tag}`", unsafe_allow_html=True)
        st.markdown(
            f'<div class="rating-bar-bg"><div class="rating-bar-fill" style="width:{pct*100:.0f}%"></div></div>',
            unsafe_allow_html=True,
        )
        st.markdown(f"Rating: **{rating}/5** — {row['comment']}")
        st.markdown("")

    st.markdown("---")
    st.subheader("TA Feedback")
    st.markdown(f'<div class="canvas-card">{summary}</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("Review the feedback above, then submit your final attempt.")
    if st.button("Submit Final Attempt", type="primary"):
        st.session_state.attempt = 2
        st.session_state.page = "submission"
        st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# SCREEN 4: Submitted Confirmation
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "submitted":
    st.markdown(
        '<div class="canvas-card" style="text-align:center">'
        '<h2 style="color:#E66000">Submitted</h2>'
        f'<p>{ASSIGNMENT_TITLE} has been submitted successfully.</p>'
        '<p style="color:#666">No further attempts are allowed.</p>'
        '</div>',
        unsafe_allow_html=True,
    )
