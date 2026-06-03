from langchain_groq import ChatGroq
from langchain_core.messages import AIMessage, SystemMessage, HumanMessage
from dotenv import load_dotenv
import streamlit as st
import time

load_dotenv()

st.set_page_config(
    page_title="NeuraChat",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; }

:root {
    --bg:      #060811;
    --border:  rgba(255,255,255,0.08);
    --accent:  #00e5ff;
    --accent2: #7b61ff;
    --text:    #e8eaf0;
    --muted:   rgba(232,234,240,0.45);
    --glow:    0 0 40px rgba(0,229,255,0.12);
}

/* Global bg + mesh */
.stApp {
    background: var(--bg) !important;
    font-family: 'DM Mono', monospace !important;
    color: var(--text) !important;
}
.stApp::before {
    content: '';
    position: fixed;
    inset: 0;
    background:
        radial-gradient(ellipse 60% 50% at 20% 20%, rgba(123,97,255,0.13) 0%, transparent 60%),
        radial-gradient(ellipse 50% 40% at 80% 80%, rgba(0,229,255,0.11) 0%, transparent 60%),
        radial-gradient(ellipse 40% 60% at 60% 10%, rgba(255,61,113,0.07) 0%, transparent 50%);
    pointer-events: none;
    z-index: 0;
}

/* Hide streamlit chrome */
#MainMenu, footer, header { visibility: hidden !important; }
.block-container {
    padding: 2rem 2rem 1rem !important;
    max-width: 860px !important;
}

/* ── Header HTML ── */
.chat-header {
    display: flex;
    align-items: center;
    gap: 14px;
    padding-bottom: 20px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 20px;
}
.logo-mark {
    width: 44px; height: 44px;
    background: linear-gradient(135deg, #7b61ff, #00e5ff);
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 22px;
    box-shadow: 0 0 24px rgba(0,229,255,0.3), 0 0 8px rgba(123,97,255,0.4);
    flex-shrink: 0;
}
.header-text h1 {
    font-family: 'Syne', sans-serif;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.5px;
    background: linear-gradient(90deg, #fff 30%, #00e5ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0; line-height: 1;
}
.header-text p {
    font-size: 11px; color: var(--muted);
    letter-spacing: 0.08em; text-transform: uppercase; margin-top: 4px;
}
.status-dot {
    margin-left: auto;
    display: flex; align-items: center; gap: 7px;
    font-size: 11px; color: var(--muted); letter-spacing: 0.06em;
}
.dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: #00e676; box-shadow: 0 0 8px #00e676;
    animation: pulse-dot 2s infinite;
}
@keyframes pulse-dot {
    0%,100% { opacity:1; transform:scale(1); }
    50%      { opacity:.5; transform:scale(.8); }
}

/* ── Message bubbles ── */
.msg-row {
    display: flex; gap: 12px; margin-bottom: 4px;
    animation: fadeUp 0.3s cubic-bezier(.22,.68,0,1.2) both;
}
@keyframes fadeUp {
    from { opacity:0; transform:translateY(12px); }
    to   { opacity:1; transform:translateY(0); }
}
.msg-row.user { flex-direction: row-reverse; }

.avatar {
    width: 34px; height: 34px; border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 15px; flex-shrink: 0; margin-top: 2px;
}
.avatar.bot {
    background: linear-gradient(135deg,rgba(123,97,255,.55),rgba(0,229,255,.4));
    border: 1px solid rgba(0,229,255,0.2);
}
.avatar.user {
    background: linear-gradient(135deg,rgba(123,97,255,.4),rgba(0,229,255,.25));
    border: 1px solid rgba(123,97,255,0.3);
}
.bubble {
    max-width: 78%;
    padding: 13px 17px;
    border-radius: 16px;
    font-size: 14px; line-height: 1.75;
    word-break: break-word;
    white-space: pre-wrap;
}
.bubble.bot {
    background: rgba(255,255,255,0.04);
    border: 1px solid var(--border);
    border-top-left-radius: 4px;
    box-shadow: var(--glow);
    color: var(--text);
}
.bubble.user {
    background: linear-gradient(135deg,rgba(123,97,255,.18),rgba(0,229,255,.12));
    border: 1px solid rgba(123,97,255,.25);
    border-top-right-radius: 4px;
    color: #fff;
}
.bubble-meta {
    font-size: 10px; color: var(--muted);
    margin-top: 5px; letter-spacing: 0.05em;
}
.msg-row.user .bubble-meta { text-align: right; }

/* Typing dots */
.typing { display:flex; align-items:center; gap:5px; padding:4px 0; }
.typing span {
    width:6px; height:6px; border-radius:50%;
    background: var(--accent);
    animation: blink 1.2s infinite;
}
.typing span:nth-child(2) { animation-delay:.2s; }
.typing span:nth-child(3) { animation-delay:.4s; }
@keyframes blink {
    0%,80%,100% { opacity:.2; transform:scale(.85); }
    40%          { opacity:1;  transform:scale(1); }
}

/* Empty state */
.empty-state {
    text-align: center; padding: 80px 20px;
    color: var(--muted);
}
.empty-icon { font-size: 56px; opacity:.25; }
.empty-state h3 {
    font-family:'Syne',sans-serif; font-size:18px;
    color: rgba(232,234,240,.45); margin:14px 0 8px;
}
.empty-state p { font-size:12px; line-height:1.6; max-width:300px; margin:0 auto; }

/* Divider */
.chat-divider {
    border: none;
    border-top: 1px solid var(--border);
    margin: 20px 0 16px;
}

/* Stats pills */
.stat-row {
    display: flex; align-items:center; gap:8px;
    margin-bottom: 14px; flex-wrap: wrap;
}
.pill {
    border-radius: 20px; padding: 4px 12px;
    font-size: 10px; letter-spacing: 0.06em;
    font-family: 'DM Mono', monospace;
}
.pill.neutral {
    background: rgba(255,255,255,0.05);
    border: 1px solid var(--border);
    color: var(--muted);
}
.pill.accent {
    background: rgba(0,229,255,0.08);
    border: 1px solid rgba(0,229,255,0.22);
    color: var(--accent);
}

/* ── Streamlit widget overrides ── */
.stTextInput > div > div > input {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    color: var(--text) !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 14px !important;
    padding: 14px 18px !important;
    caret-color: var(--accent) !important;
    transition: border-color .2s, box-shadow .2s !important;
}
.stTextInput > div > div > input:focus {
    border-color: rgba(0,229,255,.45) !important;
    box-shadow: 0 0 0 3px rgba(0,229,255,.08) !important;
    outline: none !important;
}
.stTextInput > div > div > input::placeholder { color: rgba(232,234,240,.3) !important; }

/* Send button */
div[data-testid="column"]:first-child .stButton > button {
    background: linear-gradient(135deg, #7b61ff, #00e5ff) !important;
    color: #000 !important; border: none !important;
    border-radius: 12px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important; font-size: 13px !important;
    letter-spacing: 0.05em !important;
    height: 52px !important; width: 100% !important;
    transition: opacity .2s, transform .15s !important;
}
div[data-testid="column"]:first-child .stButton > button:hover {
    opacity: .88 !important; transform: translateY(-1px) !important;
}

/* Clear button */
div[data-testid="column"]:last-child .stButton > button {
    background: rgba(255,255,255,0.04) !important;
    color: var(--muted) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 12px !important;
    height: 52px !important; width: 100% !important;
    transition: all .2s !important;
}
div[data-testid="column"]:last-child .stButton > button:hover {
    background: rgba(255,61,113,.12) !important;
    border-color: rgba(255,61,113,.35) !important;
    color: #ff3d71 !important;
}

div[data-testid="stVerticalBlock"] { gap: 0 !important; }
</style>
""", unsafe_allow_html=True)

# ── Session state ──
if "history" not in st.session_state:
    st.session_state.history = [
        SystemMessage(content="You are a helpful AI and you always help the user while talking.")
    ]
if "chat_display" not in st.session_state:
    st.session_state.chat_display = []

@st.cache_resource
def get_llm():
    return ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7)

llm = get_llm()

def current_time():
    return time.strftime("%H:%M")

def approx_tokens(messages):
    return int(sum(len(m.content.split()) * 1.3 for m in messages if hasattr(m, "content")))

# ── Header ──
st.markdown("""
<div class="chat-header">
    <div class="logo-mark">◈</div>
    <div class="header-text">
        <h1>NeuraChat</h1>
        <p>Powered by Llama 3.3 · 70B · Groq</p>
    </div>
    <div class="status-dot"><div class="dot"></div>Online</div>
</div>
""", unsafe_allow_html=True)

# ── Chat messages ──
if not st.session_state.chat_display:
    st.markdown("""
    <div class="empty-state">
        <div class="empty-icon">◈</div>
        <h3>Start a conversation</h3>
        <p>Ask anything — powered by Llama 3.3 70B on Groq's ultra-fast inference.</p>
    </div>
    """, unsafe_allow_html=True)
else:
    for msg in st.session_state.chat_display:
        role = msg["role"]
        content = msg["content"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        t = msg.get("time", "")
        icon = "◈" if role == "bot" else "▲"
        st.markdown(f"""
        <div class="msg-row {role}">
            <div class="avatar {role}">{icon}</div>
            <div style="min-width:0;flex:1">
                <div class="bubble {role}">{content}</div>
                <div class="bubble-meta">{t}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ── Divider ──
st.markdown('<hr class="chat-divider">', unsafe_allow_html=True)

# ── Stats ──
tk = approx_tokens(st.session_state.history)
mc = len(st.session_state.chat_display)
st.markdown(f"""
<div class="stat-row">
    <span class="pill neutral">~{tk} tokens</span>
    <span class="pill neutral">{mc} messages</span>
    <span class="pill accent">llama-3.3-70b-versatile</span>
</div>
""", unsafe_allow_html=True)

# ── Input row ──
col_send, col_clear = st.columns([5, 1])
with col_send:
    user_input = st.text_input(
        label="msg",
        placeholder="Message NeuraChat...",
        key="user_input",
        label_visibility="collapsed",
    )
    send = st.button("Send ↑", key="send_btn", use_container_width=True)

with col_clear:
    st.write("")  # vertical spacer
    clear = st.button("✕ Clear", key="clear_btn", use_container_width=True)

# ── Actions ──
if clear:
    st.session_state.history = [
        SystemMessage(content="You are a helpful AI and you always help the user while talking.")
    ]
    st.session_state.chat_display = []
    st.rerun()

if (send or user_input) and user_input.strip():
    query = user_input.strip()
    st.session_state.chat_display.append({"role": "user", "content": query, "time": current_time()})
    st.session_state.history.append(HumanMessage(query))

    with st.spinner("NeuraChat is thinking…"):
        response = llm.invoke(st.session_state.history)

    bot_reply = response.content
    st.session_state.history.append(AIMessage(bot_reply))
    st.session_state.chat_display.append({"role": "bot", "content": bot_reply, "time": current_time()})
    st.rerun()