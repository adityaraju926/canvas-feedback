import streamlit as st
import pathlib
from ai_feedback import generate_rubric, score_submission

# ── Constants ──────────────────────────────────────────────────────────────────
_HERE              = pathlib.Path(__file__).parent
ASSIGNMENT_DETAILS = (_HERE / "assignment_details.md").read_text()
ASSIGNMENT_PROMPT  = ASSIGNMENT_DETAILS
ASSIGNMENT_TITLE   = "Assignment 1: Classical Planning"
TERM               = "2026 Spring Term"
DUE_DATE           = "Wed Feb 11, 2026 11:59pm"

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Canvas", layout="wide")

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Base — force white bg and dark text throughout */
[data-testid="stAppViewContainer"] { background: #fff; color: #2d3b45; }
.main .block-container { padding: 1.5rem 2rem; max-width: 880px; color: #2d3b45; }
h1, h2, h3, h4, h5, h6 { color: #2d3b45 !important; }
p, li, label, div { color: #2d3b45; }

/* Sidebar */
[data-testid="stSidebar"] > div:first-child {
    background: #fff; border-right: 1px solid #e6e6e6; padding: 0;
}
[data-testid="stSidebarContent"] { padding: 0 !important; }

/* Sidebar nav */
.nav-term   { font-size: 0.75rem; color: #6b7780; padding: 16px 20px 8px; font-style: italic; }
.nav-item   { display: block; padding: 9px 20px; color: #0770A3; font-size: 0.88rem; border-left: 3px solid transparent; }
.nav-active { display: block; padding: 9px 20px; color: #0770A3; font-size: 0.88rem; font-weight: 700; border-left: 3px solid #0770A3; background: #EAF3FA; }

/* Primary button → Canvas blue */
[data-testid="stButton"] > button[kind="primary"] {
    background-color: #0770A3 !important;
    border-color: #0770A3 !important;
    color: white !important;
    font-weight: 600;
}
[data-testid="stButton"] > button[kind="primary"]:hover {
    background-color: #055a82 !important;
    border-color: #055a82 !important;
}

/* Assignment title block */
.asgn-title { font-size: 2rem; font-weight: 300; margin: 0 0 2px; color: #2d3b45; }
.asgn-due   { font-size: 0.88rem; font-weight: 700; color: #2d3b45; margin-bottom: 18px; }

/* Attempt status row */
.attempt-row {
    display: flex; align-items: center; gap: 14px;
    border: 1px solid #c7cdd1; border-radius: 4px;
    padding: 12px 16px; margin: 12px 0; background: #fff;
}
.attempt-select {
    border: 1px solid #c7cdd1; border-radius: 4px;
    padding: 5px 10px; font-size: 0.85rem;
    background: white; min-width: 110px; color: #2d3b45;
}
.status-circle {
    width: 20px; height: 20px; border-radius: 50%;
    border: 2.5px solid #2B7A0B; flex-shrink: 0;
    background: transparent; display: inline-block;
}
.s-label { font-weight: 700; font-size: 0.88rem; color: #2d3b45; }
.s-date  { font-weight: 700; font-size: 0.8rem;  color: #2B7A0B; }
.score-right { margin-left: auto; font-size: 0.78rem; color: #6b7780; text-align: right; }
.score-right .s-val { display: block; font-size: 1.1rem; font-weight: 600; color: #2d3b45; line-height: 1.3; }
.anon-line { font-size: 0.78rem; color: #6b7780; margin-top: 2px; }

/* Misc */
.attempts-allowed { font-weight: 700; font-size: 0.88rem; margin: 8px 0 14px; color: #2d3b45; }
.rating-bar-bg   { background: #e0e0e0; border-radius: 4px; height: 10px; width: 100%; margin: 4px 0 2px; }
.rating-bar-fill { background: #0770A3; border-radius: 4px; height: 10px; }
.feedback-card   { background: #f5f5f5; border-radius: 4px; padding: 16px; margin-top: 8px; line-height: 1.6; color: #2d3b45; }
</style>
""", unsafe_allow_html=True)

# ── Session state ──────────────────────────────────────────────────────────────
for k, v in {
    "page": "assignment", "attempt": 1,
    "uploaded_code": "", "uploaded_written": "",
    "rubric": None, "feedback": None, "attempt1_submitted": False,
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Sidebar nav ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f'<div class="nav-term">{TERM}</div>', unsafe_allow_html=True)
    for item in ["Home", "Announcements", "Grades", "Files", "Zoom", "Assignments", "Discussions"]:
        cls = "nav-active" if item == "Assignments" else "nav-item"
        st.markdown(f'<div class="{cls}">{item}</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# SCREEN 1 — Assignment View
# ─────────────────────────────────────────────────────────────────────────────
if st.session_state.page == "assignment":
    st.markdown(f'<div class="asgn-title">{ASSIGNMENT_TITLE}</div>', unsafe_allow_html=True)


    # Attempt status row — only shown after attempt 1 is submitted
    if st.session_state.attempt1_submitted and st.session_state.feedback:
        overall = st.session_state.feedback.get("overall_score", 0)
        st.markdown(f"""
        <div class="attempt-row">
            <select class="attempt-select" disabled><option>Attempt 1</option></select>
            <span class="status-circle"></span>
            <div>
                <div class="s-label">Review Feedback</div>
                <div class="s-date">SUBMITTED</div>
            </div>
            <div class="score-right">
                Attempt 1 Score:
                <span class="s-val">{overall:.1f} / 5.0</span>
                <div class="anon-line">Anonymous Grading: <strong>no</strong></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📋 View Feedback"):
            st.session_state.page = "feedback"
            st.rerun()

    st.markdown('<div class="attempts-allowed">2 Attempts Allowed</div>', unsafe_allow_html=True)

    with st.expander("Details"):
        st.markdown(ASSIGNMENT_DETAILS)

    st.markdown("---")

    # Bottom action button
    if not st.session_state.attempt1_submitted:
        if st.button("New Attempt", type="primary"):
            st.session_state.page = "submission"
            st.rerun()
    else:
        if st.button("Final Submit", type="primary"):
            st.session_state.attempt = 2
            st.session_state.page   = "submission"
            st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# SCREEN 2 — Submission Form
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "submission":
    st.markdown(f'<div class="asgn-title">{ASSIGNMENT_TITLE}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="asgn-due">Attempt {st.session_state.attempt} of 2</div>',
        unsafe_allow_html=True,
    )

    st.subheader("Your Submission")

    uploaded_files = st.file_uploader(
        "Upload your files (.py and/or .md)",
        type=["py", "md"],
        accept_multiple_files=True,
    )
    for f in uploaded_files:
        content = f.read().decode("utf-8")
        if f.name.endswith(".py"):
            st.session_state.uploaded_code = content
        elif f.name.endswith(".md"):
            st.session_state.uploaded_written = content

    col1, col2 = st.columns([1, 5])
    with col1:
        submit = st.button("Submit", type="primary")
    with col2:
        if st.button("Back"):
            st.session_state.page = "assignment"
            st.rerun()

    if submit:
        final_code    = st.session_state.uploaded_code
        final_written = st.session_state.uploaded_written

        if not final_code and not final_written:
            st.warning("Please upload at least one .py or .md file before submitting.")
        elif st.session_state.attempt == 1:
            with st.spinner("Generating rubric and feedback…"):
                rubric   = generate_rubric(ASSIGNMENT_PROMPT)
                feedback = score_submission(
                    ASSIGNMENT_PROMPT, rubric,
                    {"written": final_written, "code": final_code, "language": "Python"},
                )
            st.session_state.rubric             = rubric
            st.session_state.feedback           = feedback
            st.session_state.attempt1_submitted = True
            st.session_state.page               = "feedback"
            st.rerun()
        else:
            st.session_state.page = "submitted"
            st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# SCREEN 3 — Feedback (Attempt 1 only)
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "feedback":
    feedback      = st.session_state.feedback
    rubric_scores = feedback.get("rubric_scores", [])
    overall       = feedback.get("overall_score", 0)
    summary       = feedback.get("summary", "")

    st.markdown(f'<div class="asgn-title">{ASSIGNMENT_TITLE}</div>', unsafe_allow_html=True)
    st.markdown('<div class="asgn-due">Attempt 1 — Feedback</div>', unsafe_allow_html=True)

    st.markdown(f"**Overall Score: {overall:.1f} / 5.0**")
    st.progress((overall - 1) / 4)
    st.markdown("---")
    st.subheader("Rubric Breakdown")

    for row in rubric_scores:
        rating = row.get("rating", 0)
        pct    = (rating - 1) / 4
        tag    = "Code" if row.get("type") == "code" else "Written"
        st.markdown(f"**{row['component']}** &nbsp; `{tag}`", unsafe_allow_html=True)
        st.markdown(
            f'<div class="rating-bar-bg">'
            f'<div class="rating-bar-fill" style="width:{pct*100:.0f}%"></div></div>',
            unsafe_allow_html=True,
        )
        st.markdown(f"Rating: **{rating}/5** — {row['comment']}")
        st.markdown("")

    st.markdown("---")
    st.subheader("TA Feedback")
    st.markdown(f'<div class="feedback-card">{summary}</div>', unsafe_allow_html=True)
    st.markdown("---")

    col1, col2 = st.columns([2, 3])
    with col1:
        if st.button("Back to Assignment"):
            st.session_state.page = "assignment"
            st.rerun()
    with col2:
        if st.button("Submit Final Attempt", type="primary"):
            st.session_state.attempt = 2
            st.session_state.page   = "submission"
            st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# SCREEN 4 — Submitted Confirmation
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "submitted":
    st.markdown(f'<div class="asgn-title">{ASSIGNMENT_TITLE}</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="border:1px solid #c7cdd1;border-radius:4px;padding:32px;text-align:center;margin-top:24px;">
        <div style="color:#2B7A0B;font-size:1.1rem;font-weight:700;margin-bottom:10px;">&#10003; Submitted</div>
        <p style="margin:0 0 8px;color:#2d3b45;">Your final submission has been received.</p>
        <p style="color:#6b7780;font-size:0.88rem;margin:0;">No further attempts are allowed.</p>
    </div>
    """, unsafe_allow_html=True)
