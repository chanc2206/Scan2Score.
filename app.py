import streamlit as st
import json
import base64
import os
import httpx
from PIL import Image
import io

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Scan2Score – AI Answer Evaluator",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

:root {
    --bg: #0a0a0f;
    --surface: #13131a;
    --surface2: #1c1c28;
    --accent: #7c6aff;
    --text: #e8e8f0;
    --muted: #888899;
    --border: #2a2a3a;
}
html, body, [class*="css"] { font-family:'Sora',sans-serif; background:var(--bg); color:var(--text); }
#MainMenu,footer,header { visibility:hidden; }
.stDeployButton { display:none; }
.stApp { background:linear-gradient(135deg,#0a0a0f 0%,#0d0d1a 50%,#0a0f0a 100%); }

.hero-header {
    text-align:center; padding:2.5rem 0 1.5rem;
    background:linear-gradient(180deg,rgba(124,106,255,0.08) 0%,transparent 100%);
    border-radius:24px; margin-bottom:2rem;
}
.hero-title {
    font-size:3rem; font-weight:800;
    background:linear-gradient(135deg,#7c6aff,#ff6a9d,#6affd4);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    background-clip:text; letter-spacing:-1px; margin:0;
}
.hero-subtitle { color:var(--muted); font-size:1.05rem; font-weight:300; margin-top:0.5rem; }

.score-display {
    background:linear-gradient(135deg,rgba(124,106,255,0.15),rgba(255,106,157,0.1));
    border:1px solid rgba(124,106,255,0.3); border-radius:20px;
    padding:2rem; text-align:center; margin:1.5rem 0;
}
.score-number { font-size:4rem; font-weight:800; font-family:'JetBrains Mono',monospace; }
.score-label { color:var(--muted); font-size:0.9rem; letter-spacing:2px; text-transform:uppercase; margin-top:0.25rem; }
.accuracy-bar-container { background:var(--surface2); border-radius:100px; height:12px; overflow:hidden; margin:0.75rem 0; }
.accuracy-bar-fill { height:100%; border-radius:100px; }

.section-label { font-size:0.75rem; font-weight:600; letter-spacing:2px; text-transform:uppercase; color:var(--accent); margin-bottom:0.5rem; }
.expected-box {
    background:rgba(106,255,212,0.05); border:1px solid rgba(106,255,212,0.2);
    border-radius:12px; padding:1rem 1.25rem; font-family:'JetBrains Mono',monospace;
    font-size:0.88rem; line-height:1.7; color:#c0ffe8;
}
.feedback-box {
    background:rgba(124,106,255,0.05); border:1px solid rgba(124,106,255,0.2);
    border-radius:12px; padding:1rem 1.25rem; font-size:0.92rem; line-height:1.75; color:var(--text);
}
.keyword-tag { display:inline-block; border-radius:100px; padding:0.2rem 0.75rem; font-size:0.78rem; font-weight:600; margin:0.2rem; }
.keyword-tag.present { background:rgba(34,197,94,0.1); border:1px solid rgba(34,197,94,0.3); color:#86efac; }
.keyword-tag.missing { background:rgba(239,68,68,0.1); border:1px solid rgba(239,68,68,0.3); color:#fca5a5; }

.api-info-box {
    background:rgba(106,255,212,0.05); border:1px solid rgba(106,255,212,0.25);
    border-radius:12px; padding:0.9rem 1.1rem; font-size:0.82rem; line-height:1.8; color:#aaffdd; margin-bottom:1rem;
}
.stTextArea textarea { background:var(--surface)!important; border:1px solid var(--border)!important; border-radius:12px!important; color:var(--text)!important; font-family:'Sora',sans-serif!important; }
.stTextArea textarea:focus { border-color:var(--accent)!important; box-shadow:0 0 0 2px rgba(124,106,255,0.2)!important; }
.stNumberInput input, .stTextInput input { background:var(--surface)!important; border:1px solid var(--border)!important; border-radius:12px!important; color:var(--text)!important; }
.stTextInput input { font-family:'JetBrains Mono',monospace!important; font-size:0.85rem!important; }
.stButton>button {
    background:linear-gradient(135deg,#7c6aff,#9c6aff)!important; color:white!important;
    border:none!important; border-radius:12px!important; font-family:'Sora',sans-serif!important;
    font-weight:600!important; font-size:1rem!important; padding:0.65rem 2rem!important;
    transition:all 0.2s!important; width:100%!important;
}
.stButton>button:hover { transform:translateY(-2px)!important; box-shadow:0 8px 25px rgba(124,106,255,0.4)!important; }
[data-testid="stSidebar"] { background:var(--surface)!important; border-right:1px solid var(--border)!important; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def get_color(pct: float) -> str:
    return "#22c55e" if pct >= 80 else "#f59e0b" if pct >= 50 else "#ef4444"


def get_api_key_from_config() -> str:
    try:
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GROQ_API_KEY", "")


def image_to_base64(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")


def evaluate_answer_groq(api_key: str, question: str, marks: int,
                          subject: str, difficulty: str, image_bytes: bytes,
                          media_type: str) -> dict:
    """Call Groq free API (llama-4-scout) with vision to evaluate the answer."""

    b64 = image_to_base64(image_bytes)

    prompt = f"""You are an expert academic evaluator.

Look at the handwritten or typed answer in the image and evaluate it.

Question: {question}
Subject: {subject}
Difficulty: {difficulty}
Maximum Marks: {marks}

Instructions:
1. Extract all text visible in the image (OCR).
2. Evaluate the answer's correctness and completeness against the question.
3. Return ONLY a valid raw JSON object — no markdown fences, no extra text whatsoever.

Required JSON schema (fill every field):
{{
  "extracted_text": "verbatim text from the image",
  "expected_answer": "what a complete model answer should contain (2-4 sentences)",
  "score": <integer 0 to {marks}>,
  "accuracy_percent": <integer 0 to 100>,
  "grade": "one of: A+ A B+ B C D F",
  "key_concepts_present": ["concept1", "concept2"],
  "key_concepts_missing": ["concept3", "concept4"],
  "strengths": "1-2 sentences on what the student did well",
  "improvements": "1-2 sentences of specific actionable feedback",
  "overall_feedback": "2-3 sentence honest and encouraging summary"
}}"""

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": "meta-llama/llama-4-scout-17b-16e-instruct",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{media_type};base64,{b64}"
                        }
                    },
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }
        ],
        "max_tokens": 1500,
        "temperature": 0.2,
    }

    response = httpx.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=60,
    )

    if response.status_code != 200:
        raise Exception(f"Groq API error {response.status_code}: {response.text}")

    raw = response.json()["choices"][0]["message"]["content"].strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.markdown('<hr style="border-top:1px solid #2a2a3a;margin:1rem 0;">', unsafe_allow_html=True)

    preconfigured_key = get_api_key_from_config()
    if preconfigured_key:
        api_key = preconfigured_key
        st.markdown("""
        <div style='font-size:0.8rem;color:#86efac;background:rgba(34,197,94,0.08);
                    border:1px solid rgba(34,197,94,0.25);border-radius:8px;padding:0.6rem 0.9rem;'>
        ✅ Groq API key loaded from config
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="api-info-box">
        🔑 <b>Get a FREE Groq API key:</b><br>
        <a href="https://console.groq.com/keys" target="_blank"
           style="color:#6affd4;text-decoration:underline;">console.groq.com/keys</a><br>
        ✅ No credit card &nbsp;·&nbsp; Completely free<br>
        ✅ Very fast inference (LPU chips)
        </div>""", unsafe_allow_html=True)
        api_key = st.text_input(
            "Paste your Groq API key",
            type="password",
            placeholder="gsk_...",
        )

    st.markdown('<hr style="border-top:1px solid #2a2a3a;margin:1rem 0;">', unsafe_allow_html=True)

    subject = st.selectbox("Subject", [
        "General","Mathematics","Physics","Chemistry","Biology",
        "History","Geography","English","Computer Science","Economics"
    ])
    difficulty = st.selectbox("Difficulty Level", ["Easy","Medium","Hard","Advanced"], index=1)

    st.markdown('<hr style="border-top:1px solid #2a2a3a;margin:1rem 0;">', unsafe_allow_html=True)
    st.markdown("""
    <div style='font-size:0.82rem;color:#888899;line-height:1.85;'>
    <b style='color:#c0b4ff;'>Steps</b><br>
    1. Paste your Groq API key<br>
    2. Enter the question &amp; max marks<br>
    3. Choose subject &amp; difficulty<br>
    4. Upload the answer image<br>
    5. Click <b>Evaluate ⚡</b><br><br>
    <b style='color:#c0b4ff;'>Model</b><br>
    llama-4-scout-17b (vision)<br>
    <span style='color:#6affd4;'>100% Free · No billing needed</span>
    </div>""", unsafe_allow_html=True)


# ── Main ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
  <h1 class="hero-title">🔍 Scan2Score</h1>
  <p class="hero-subtitle">
    Powered by Groq + Llama 4 Scout (100% Free) &nbsp;·&nbsp;
    Upload an answer image &nbsp;·&nbsp; Get instant scores &amp; feedback
  </p>
</div>
""", unsafe_allow_html=True)

col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    st.markdown('<div class="section-label">📝 Question Setup</div>', unsafe_allow_html=True)

    question = st.text_area(
        "Question",
        placeholder="e.g. Explain Newton's Second Law of Motion with examples...",
        height=140,
        label_visibility="collapsed",
    )

    marks = st.number_input("Maximum Marks", min_value=1, max_value=100, value=10, step=1)

    st.markdown('<div class="section-label" style="margin-top:1rem;">📸 Answer Image</div>',
                unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Upload answer image (JPG, PNG, WEBP)",
        type=["jpg","jpeg","png","webp"],
        label_visibility="collapsed",
    )

    if uploaded:
        st.image(uploaded, caption="Uploaded Answer Sheet", use_container_width=True)

    can_evaluate = bool(question and uploaded and api_key)
    evaluate_btn = st.button("⚡ Evaluate Answer", disabled=not can_evaluate)

    if not api_key and (question or uploaded):
        st.warning("⚠️ Enter your Groq API key in the sidebar to continue.")


# ── Results ───────────────────────────────────────────────────────────────────
with col_right:
    if "result" not in st.session_state:
        st.markdown("""
        <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;
                    text-align:center;padding:4rem 2rem;
                    background:rgba(124,106,255,0.04);border:1px dashed rgba(124,106,255,0.2);
                    border-radius:20px;margin-top:1.5rem;">
          <div style="font-size:3.5rem;margin-bottom:1rem;">📊</div>
          <div style="font-size:1.1rem;font-weight:600;color:#c0b4ff;">Results appear here</div>
          <div style="color:#888899;font-size:0.88rem;margin-top:0.5rem;max-width:260px;">
            Fill in the question, upload the image, and click Evaluate
          </div>
        </div>""", unsafe_allow_html=True)

    if evaluate_btn and can_evaluate:
        with st.spinner("🔍 Llama 4 is reading & evaluating the answer…"):
            try:
                img_bytes = uploaded.read()
                ext = uploaded.name.rsplit(".", 1)[-1].lower()
                mt_map = {"jpg":"image/jpeg","jpeg":"image/jpeg","png":"image/png","webp":"image/webp"}
                media_type = mt_map.get(ext, "image/jpeg")

                result = evaluate_answer_groq(
                    api_key, question, marks, subject, difficulty, img_bytes, media_type
                )
                st.session_state["result"] = result
                st.rerun()
            except json.JSONDecodeError:
                st.error("Model returned an unexpected format. Please try again.")
            except Exception as e:
                err = str(e)
                if "401" in err or "invalid_api_key" in err.lower():
                    st.error("❌ Invalid Groq API key. Check it at console.groq.com/keys")
                elif "429" in err:
                    st.error("⏳ Rate limit hit. Wait a few seconds and try again.")
                else:
                    st.error(f"Evaluation failed: {err}")

    if "result" in st.session_state:
        r = st.session_state["result"]
        acc = int(r.get("accuracy_percent", 0))
        score = r.get("score", 0)
        color = get_color(acc)

        st.markdown(f"""
        <div class="score-display">
          <div class="score-number" style="color:{color};">{score}/{marks}</div>
          <div class="score-label">Score &nbsp;·&nbsp; {r.get('grade','N/A')} Grade</div>
          <div style="margin-top:1.2rem;">
            <div style="display:flex;justify-content:space-between;font-size:0.82rem;color:#888899;margin-bottom:6px;">
              <span>Accuracy</span>
              <span style="color:{color};font-weight:700;">{acc}%</span>
            </div>
            <div class="accuracy-bar-container">
              <div class="accuracy-bar-fill"
                style="width:{acc}%;background:linear-gradient(90deg,{color}88,{color});"></div>
            </div>
          </div>
        </div>""", unsafe_allow_html=True)

        with st.expander("📖 Extracted Answer Text (OCR)", expanded=False):
            st.markdown(f"""
            <div class="expected-box" style="color:#dde8ff;background:rgba(124,106,255,0.05);border-color:rgba(124,106,255,0.2);">
              {r.get('extracted_text','—')}
            </div>""", unsafe_allow_html=True)

        st.markdown('<div class="section-label" style="margin-top:1rem;">✅ Expected Answer</div>',
                    unsafe_allow_html=True)
        st.markdown(f'<div class="expected-box">{r.get("expected_answer","—")}</div>',
                    unsafe_allow_html=True)

        st.markdown('<div class="section-label" style="margin-top:1rem;">🔑 Key Concepts</div>',
                    unsafe_allow_html=True)
        present = r.get("key_concepts_present", [])
        missing = r.get("key_concepts_missing", [])
        tags_html = "".join(f'<span class="keyword-tag present">✓ {k}</span>' for k in present)
        tags_html += "".join(f'<span class="keyword-tag missing">✗ {k}</span>' for k in missing)
        st.markdown(tags_html or '<span style="color:#888899;font-size:0.85rem;">None returned.</span>',
                    unsafe_allow_html=True)

        st.markdown('<div class="section-label" style="margin-top:1rem;">💡 Feedback</div>',
                    unsafe_allow_html=True)
        tab1, tab2, tab3 = st.tabs(["Overall", "Strengths", "Improvements"])
        with tab1:
            st.markdown(f'<div class="feedback-box">{r.get("overall_feedback","—")}</div>',
                        unsafe_allow_html=True)
        with tab2:
            st.markdown(f'<div class="feedback-box">{r.get("strengths","—")}</div>',
                        unsafe_allow_html=True)
        with tab3:
            st.markdown(f'<div class="feedback-box">{r.get("improvements","—")}</div>',
                        unsafe_allow_html=True)

        st.markdown('<hr style="border-top:1px solid #2a2a3a;margin:1.5rem 0;">',
                    unsafe_allow_html=True)
        if st.button("🔄 Evaluate Another Answer"):
            del st.session_state["result"]
            st.rerun()
