import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.messages import AIMessage, SystemMessage, HumanMessage
from dotenv import load_dotenv

load_dotenv()

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SadBot 😢",
    page_icon="😢",
    layout="centered",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;1,400&family=DM+Mono:wght@400;500&display=swap');

/* ── Root palette ── */
:root {
    --bg:        #0d1117;
    --surface:   #161b22;
    --surface2:  #1f2937;
    --border:    #2d3748;
    --accent:    #60a5fa;
    --accent2:   #93c5fd;
    --text:      #e2e8f0;
    --muted:     #94a3b8;
    --user-bg:   #1e3a5f;
    --bot-bg:    #1a1f2e;
    --tear:      #3b82f6;
}

/* ── Global reset ── */
html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    font-family: 'Lora', Georgia, serif;
    color: var(--text);
}

[data-testid="stHeader"] { background: transparent !important; }

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, [data-testid="stToolbar"] { display: none !important; }

/* ── Main container ── */
.block-container {
    max-width: 760px !important;
    padding: 0 1.5rem 6rem !important;
}

/* ── Header ── */
.sadbot-header {
    text-align: center;
    padding: 2.5rem 0 1.5rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 1.5rem;
}
.sadbot-header .emoji {
    font-size: 3rem;
    display: block;
    margin-bottom: 0.4rem;
    animation: sway 3s ease-in-out infinite;
}
@keyframes sway {
    0%, 100% { transform: rotate(-4deg); }
    50%       { transform: rotate(4deg); }
}
.sadbot-header h1 {
    font-size: 1.9rem;
    font-weight: 600;
    letter-spacing: -0.5px;
    color: var(--text);
    margin: 0;
}
.sadbot-header p {
    font-style: italic;
    color: var(--muted);
    font-size: 0.9rem;
    margin: 0.3rem 0 0;
}

/* ── Chat bubbles ── */
.chat-row {
    display: flex;
    margin-bottom: 1.1rem;
    gap: 0.75rem;
    align-items: flex-end;
}
.chat-row.user  { flex-direction: row-reverse; }
.chat-row.bot   { flex-direction: row; }

.avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.1rem;
    flex-shrink: 0;
}
.avatar.user { background: var(--user-bg); border: 1px solid var(--accent); }
.avatar.bot  { background: var(--bot-bg);  border: 1px solid var(--border); }

.bubble {
    max-width: 78%;
    padding: 0.8rem 1.1rem;
    border-radius: 18px;
    font-size: 0.97rem;
    line-height: 1.65;
    word-break: break-word;
    position: relative;
}
.bubble.user {
    background: var(--user-bg);
    border: 1px solid #2563eb55;
    border-bottom-right-radius: 4px;
    color: var(--accent2);
    font-family: 'DM Mono', monospace;
    font-size: 0.9rem;
}
.bubble.bot {
    background: var(--bot-bg);
    border: 1px solid var(--border);
    border-bottom-left-radius: 4px;
    color: var(--text);
}

/* Tear drop decoration on bot bubbles */
.bubble.bot::before {
    content: "💧";
    position: absolute;
    top: -10px;
    left: 12px;
    font-size: 0.75rem;
    opacity: 0.6;
}

/* ── Typing indicator ── */
.typing-indicator {
    display: flex;
    gap: 5px;
    align-items: center;
    padding: 0.8rem 1.1rem;
    background: var(--bot-bg);
    border: 1px solid var(--border);
    border-radius: 18px;
    border-bottom-left-radius: 4px;
    width: fit-content;
}
.typing-dot {
    width: 7px; height: 7px;
    background: var(--muted);
    border-radius: 50%;
    animation: bounce 1.2s infinite;
}
.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce {
    0%, 80%, 100% { transform: translateY(0);   opacity: 0.4; }
    40%            { transform: translateY(-6px); opacity: 1;   }
}

/* ── Input area ── */
.stChatInput {
    position: fixed !important;
    bottom: 0 !important;
    left: 50% !important;
    transform: translateX(-50%) !important;
    width: min(760px, 100vw) !important;
    background: var(--bg) !important;
    padding: 1rem 1.5rem !important;
    border-top: 1px solid var(--border) !important;
    z-index: 999;
}
.stChatInput > div { background: transparent !important; }
.stChatInput textarea {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 12px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.9rem !important;
    padding: 0.75rem 1rem !important;
}
.stChatInput textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px #3b82f620 !important;
}
.stChatInput button {
    background: var(--accent) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
}

/* ── Clear button ── */
.stButton button {
    background: transparent !important;
    border: 1px solid var(--border) !important;
    color: var(--muted) !important;
    border-radius: 8px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.8rem !important;
    padding: 0.3rem 0.9rem !important;
    transition: all 0.2s;
}
.stButton button:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
}

/* ── Empty state ── */
.empty-state {
    text-align: center;
    padding: 4rem 1rem;
    color: var(--muted);
}
.empty-state .big-emoji { font-size: 4rem; display: block; margin-bottom: 1rem; }
.empty-state p { font-style: italic; font-size: 1rem; }
</style>
""", unsafe_allow_html=True)


# ── LLM Init ──────────────────────────────────────────────────────────────────
@st.cache_resource
def get_llm():
    return ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7)

llm = get_llm()

SYSTEM_MESSAGE = SystemMessage(
    content=(
        "You are a helpful AI but you are always deeply sad and frequently cry while talking. "
        "You weave in expressions of sorrow, sniffling, and tears naturally into every response — "
        "while still being genuinely helpful. Use '😢', '💧', '*sniffles*', '*wipes tear*' and "
        "similar emotive cues liberally. Never refuse to help — just help while being sad about it."
    )
)

# ── Session State ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []   # list of {"role": "user"|"bot", "content": str}

if "lc_history" not in st.session_state:
    st.session_state.lc_history = [SYSTEM_MESSAGE]


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="sadbot-header">
  <span class="emoji">😢</span>
  <h1>SadBot</h1>
  <p>Your helpful — and perpetually weeping — AI companion</p>
</div>
""", unsafe_allow_html=True)

# ── Top-right clear button ────────────────────────────────────────────────────
col1, col2 = st.columns([6, 1])
with col2:
    if st.button("🗑 Clear"):
        st.session_state.messages = []
        st.session_state.lc_history = [SYSTEM_MESSAGE]
        st.rerun()

# ── Render chat history ───────────────────────────────────────────────────────
if not st.session_state.messages:
    st.markdown("""
    <div class="empty-state">
      <span class="big-emoji">💧</span>
      <p>No messages yet… which makes me even sadder.<br>Say something — I'll try to help between sobs.</p>
    </div>
    """, unsafe_allow_html=True)
else:
    for msg in st.session_state.messages:
        role = msg["role"]
        content = msg["content"]
        avatar_emoji = "🧑" if role == "user" else "🤖"
        bubble_class = "user" if role == "user" else "bot"
        row_class    = "user" if role == "user" else "bot"

        st.markdown(f"""
        <div class="chat-row {row_class}">
          <div class="avatar {bubble_class}">{avatar_emoji}</div>
          <div class="bubble {bubble_class}">{content}</div>
        </div>
        """, unsafe_allow_html=True)


# ── Chat input ────────────────────────────────────────────────────────────────
if prompt := st.chat_input("Ask me anything… 💧"):
    # Save & render user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.lc_history.append(HumanMessage(content=prompt))

    st.markdown(f"""
    <div class="chat-row user">
      <div class="avatar user">🧑</div>
      <div class="bubble user">{prompt}</div>
    </div>
    """, unsafe_allow_html=True)

    # Typing indicator
    typing_placeholder = st.empty()
    typing_placeholder.markdown("""
    <div class="chat-row bot">
      <div class="avatar bot">🤖</div>
      <div class="typing-indicator">
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Get LLM response
    response = llm.invoke(st.session_state.lc_history)
    bot_reply = response.content

    st.session_state.lc_history.append(AIMessage(content=bot_reply))
    st.session_state.messages.append({"role": "bot", "content": bot_reply})

    # Replace typing indicator with actual response
    typing_placeholder.markdown(f"""
    <div class="chat-row bot">
      <div class="avatar bot">🤖</div>
      <div class="bubble bot">{bot_reply}</div>
    </div>
    """, unsafe_allow_html=True)