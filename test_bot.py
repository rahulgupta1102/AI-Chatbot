import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from pathlib import Path
import os, json, time
from datetime import datetime
from uuid import uuid4

# ------------------------
# CONFIGURATION
# ------------------------
st.set_page_config(page_title="AI Chatbot (Groq)", page_icon="🤖", layout="wide")

# Load API key from .env
env_path = Path(r"C:\chatbot_app\Genai\run_app\.env")
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    st.error("⚠️ GROQ_API_KEY not found in .env file.")
    st.stop()

client = Groq(api_key=groq_api_key)

# ------------------------
# CHAT HISTORY MANAGEMENT
# ------------------------
HISTORY_FILE = Path("chat_history.json")

def load_history():
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []
    return []

def save_history(data):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if "messages" not in st.session_state:
    st.session_state.messages = load_history()
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

# ------------------------
# CSS STYLING
# ------------------------
st.markdown("""
<style>
.chat-container {
  display:flex;
  flex-direction:column-reverse;  /* ✅ newest messages on top */
  gap:12px;
  padding:12px;
}
.msg-row {display:flex; gap:12px; align-items:flex-end;}
.msg-row.user {justify-content:flex-end;}
.avatar {width:36px;height:36px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:18px;}
.bubble {max-width:70%;padding:12px 14px;border-radius:14px;box-shadow:0 4px 14px rgba(0,0,0,0.1);white-space:pre-wrap;word-wrap:break-word;}
.dark .bubble.user {background:linear-gradient(135deg,#0b84ff,#3db2ff);color:white;}
.dark .bubble.bot {background:#1f2937;color:#e5e7eb;}
.light .bubble.user {background:#e6f0ff;color:#0b1a3a;}
.light .bubble.bot {background:#f1f5f9;color:#0b1a3a;}
.meta {font-size:11px;opacity:0.6;margin-top:6px;}
#MainMenu, footer, header, [data-testid="stToolbar"] {display:none !important;}
</style>
""", unsafe_allow_html=True)

# ------------------------
# SIDEBAR SETTINGS
# ------------------------
with st.sidebar:
    st.title("⚙️ Settings")
    model = st.text_input("Model", "llama-3.1-8b-instant")
    temperature = st.slider("Temperature", 0.0, 1.0, 0.7)
    max_tokens = st.slider("Max Tokens", 64, 2048, 256)
    top_p = st.slider("Top-p", 0.0, 1.0, 0.95)
    st.checkbox("Save chat history", key="persist", value=True)
    if st.button("🗑️ Clear History"):
        if HISTORY_FILE.exists():
            HISTORY_FILE.unlink()
        st.session_state.messages = []
        st.success("History cleared ✅")

# ------------------------
# HEADER BAR
# ------------------------
col1, col2 = st.columns([1, 3])
with col1:
    st.session_state.dark_mode = st.checkbox("🌙 Dark mode", value=st.session_state.dark_mode)
with col2:
    st.markdown("<div style='text-align:right;opacity:0.7'>Advanced Groq Chatbot</div>", unsafe_allow_html=True)

theme = "dark" if st.session_state.dark_mode else "light"
st.markdown(f"<div class='{theme}'>", unsafe_allow_html=True)

# ------------------------
# MESSAGE HANDLING
# ------------------------
def add_message(role, content):
    msg = {
        "id": str(uuid4()),
        "role": role,
        "content": content,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    st.session_state.messages.append(msg)
    if st.session_state.persist:
        save_history(st.session_state.messages)

def get_conversation():
    history = [{"role": "system", "content": "You are a friendly and helpful AI assistant."}]
    for m in st.session_state.messages[-10:]:
        role = "assistant" if m["role"] == "bot" else m["role"]
        history.append({"role": role, "content": m["content"]})
    return history

def generate_response(prompt):
    add_message("user", prompt)
    with st.spinner("Thinking..."):
        try:
            resp = client.chat.completions.create(
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=top_p,
                messages=get_conversation()
            )
            # ✅ Correct extraction of Groq response
            answer = None
            try:
                answer = resp.choices[0].message["content"]
            except Exception:
                if hasattr(resp.choices[0], "message"):
                    answer = resp.choices[0].message.content
                elif hasattr(resp.choices[0], "text"):
                    answer = resp.choices[0].text
                else:
                    answer = "⚠️ No content received from API."

            add_message("bot", answer)
        except Exception as e:
            add_message("bot", f"⚠️ API Error: {e}")

# ------------------------
# USER INPUT
# ------------------------
with st.form("chat_form", clear_on_submit=True):
    user_prompt = st.text_input("💬 Ask something:", "", placeholder="Type your question...")
    send = st.form_submit_button("Send")
    if send and user_prompt.strip():
        generate_response(user_prompt.strip())

# ------------------------
# RENDER CHAT MESSAGES (latest first)
# ------------------------
def render():
    html = "<div class='chat-container'>"
    for m in st.session_state.messages:  # no reversed(), CSS handles ordering
        ts = m.get("timestamp", "")
        try:
            time_fmt = datetime.fromisoformat(ts.replace("Z", "")).strftime("%H:%M")
        except Exception:
            time_fmt = "--:--"
        if m["role"] == "user":
            html += f"""
            <div class='msg-row user'>
              <div style='display:flex;flex-direction:column;align-items:flex-end;'>
                <div class='bubble user'>{m['content']}</div>
                <div class='meta'>{time_fmt} You</div>
              </div>
              <div class='avatar' style='background:#0b84ff;color:white;'>👤</div>
            </div>"""
        else:
            html += f"""
            <div class='msg-row'>
              <div class='avatar' style='background:#111827;color:white;'>🤖</div>
              <div style='display:flex;flex-direction:column;'>
                <div class='bubble bot'>{m['content']}</div>
                <div class='meta'>{time_fmt} Assistant</div>
              </div>
            </div>"""
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

render()

# ------------------------
# FOOTER BUTTONS
# ------------------------
col1, col2 = st.columns([1, 3])
with col1:
    if st.button("🧹 Clear Chat"):
        st.session_state.messages = []
        if HISTORY_FILE.exists():
            HISTORY_FILE.unlink()
        st.experimental_rerun()
with col2:
    st.markdown(f"<div style='text-align:right;opacity:0.7;font-size:12px;'>Model: {model} | Temp: {temperature}</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)
