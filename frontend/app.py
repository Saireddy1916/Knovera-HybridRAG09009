# frontend/app.py
# Replace the entire contents of your existing frontend/app.py.

import html
import logging
import os
import re
import uuid

import requests
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv


API_URL = os.getenv(
    "RAG_API_URL",
    "http://127.0.0.1:8001",
).rstrip("/")

LOGGER = logging.getLogger("knowledgemind.ui")


# ─────────────────────────────────────────────────────────────
# PAGE CONFIGURATION
# ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="KnowledgeMind · Your company companion",
    page_icon="✳️",
    layout="wide",
    initial_sidebar_state="auto",
)

st.set_option("client.toolbarMode", "minimal")


# ─────────────────────────────────────────────────────────────
# DESIGN SYSTEM
# ─────────────────────────────────────────────────────────────

st.html("""
<style>
:root {
    --km-violet: #7047eb;
    --km-ink: #211b36;
    --km-muted: #736d84;
}

.stApp {
    background: #faf9fd;
    color: var(--km-ink);
}

html, body, input, textarea, button {
    font-family: "Segoe UI", Arial, sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stAppDeployButton"] {
    display: none;
}

[data-testid="stMainBlockContainer"] {
    max-width: 1190px;
    padding: 2rem 3.6rem 7rem;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background:
        radial-gradient(
            ellipse at 0% 100%,
            #54369a 0%,
            transparent 60%
        ),
        #261a49;
    border-right: 0;
    min-width: 274px;
    max-width: 294px;
}

[data-testid="stSidebarContent"] {
    padding-top: 0.3rem;
}

[data-testid="stSidebarUserContent"] {
    padding: 1.25rem 1.25rem 2rem;
}

[data-testid="stSidebar"]
[data-testid="stSidebarCollapseButton"] button {
    color: #eee9ff;
}

[data-testid="stSidebar"] hr {
    border-color: #ffffff20;
    margin: 0.8rem 0;
}

.km-brand {
    display: flex;
    align-items: center;
    gap: 11px;
    margin: 0 0 29px;
}

.km-logo {
    display: grid;
    place-items: center;
    width: 41px;
    height: 41px;
    border-radius: 13px;
    color: white;
    font-size: 29px;
    font-weight: 600;
    background: #8c68fc;
    box-shadow: inset 0 0 0 1px #ffffff30;
}

.km-brand-name {
    color: #fff;
    font-size: 21px;
    letter-spacing: -0.7px;
    font-weight: 700;
}

.km-brand-sub {
    color: #c4b6e6;
    font-size: 11px;
    letter-spacing: 1.1px;
    margin-top: 3px;
}

.km-side-label {
    color: #c0b3de;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.7px;
    margin: 22px 0 10px;
}

.km-side-note {
    color: #cabfe1;
    font-size: 12px;
    line-height: 1.7;
    padding: 6px 2px;
}

.st-key-new_chat button {
    min-height: 47px;
    border: 1px solid #a78aff;
    border-radius: 12px;
    background: #7447df;
    color: #fff;
    box-shadow: 0 5px 16px #12082430;
}

.st-key-new_chat button:hover {
    background: #8053ea;
    color: white;
    border-color: #bfa8ff;
}

[class*="st-key-thread_"] button {
    justify-content: flex-start;
    text-align: left;
    min-height: 43px;
    border-radius: 10px;
    color: #e4dcf7;
    border: 1px solid transparent;
    background: transparent;
}

[class*="st-key-thread_"] button:hover {
    background: #ffffff12;
    color: white;
}

[class*="st-key-thread_"] button[kind="primary"] {
    background: #ffffff15;
    border: 1px solid #c6b7ee35;
    color: #fff;
}

[class*="st-key-thread_"] button p {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    max-width: 188px;
    font-size: 13px;
}

.st-key-export_chat button {
    min-height: 43px;
    justify-content: flex-start;
    color: #eee7ff;
    border: 1px solid #ffffff26;
    background: #ffffff08;
    border-radius: 11px;
}

.st-key-export_chat button:hover {
    background: #ffffff14;
    color: white;
    border-color: #ffffff55;
}

.st-key-export_chat button:disabled {
    opacity: 0.5;
}

.km-side-card {
    margin-top: 27px;
    padding: 21px 18px;
    border: 1px solid #ffffff22;
    background: linear-gradient(
        135deg,
        #ffffff10,
        #ffffff04
    );
    border-radius: 17px;
}

.km-side-card .km-mini-star {
    color: #dcceff;
    font-size: 25px;
}

.km-side-card h3 {
    color: #fff;
    font-size: 17px;
    font-weight: 600;
    margin: 12px 0 7px;
    padding: 0;
}

.km-side-card p {
    color: #d3c7e8;
    font-size: 12px;
    line-height: 1.7;
    margin: 0;
}

.km-side-footer {
    color: #baabd7;
    font-size: 10px;
    letter-spacing: 1.25px;
    margin-top: 24px;
}

/* Top navigation */

.st-key-topbar {
    border-bottom: 1px solid #ece8f3;
    padding-bottom: 19px;
}

.km-eyebrow {
    color: #70647e;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.9px;
}

.km-page-title {
    color: #302746;
    font-size: 18px;
    font-weight: 650;
    margin-top: 5px;
}

.st-key-topbar button {
    border: 1px solid #e9e3f2;
    background: white;
    color: #655c79;
    font-size: 12px;
    border-radius: 99px;
}

/* Welcome area */

.km-hero {
    position: relative;
    display: flex;
    align-items: center;
    gap: 18px;
    padding: 43px 0 31px;
    isolation: isolate;
}

.km-hero-copy {
    flex: 1;
    z-index: 1;
}

.km-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    color: #6743c2;
    background: #f0eaff;
    border: 1px solid #e4d8ff;
    padding: 6px 11px;
    border-radius: 50px;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.9px;
}

.km-hero h1 {
    color: #261c39;
    font-size: clamp(38px, 4.2vw, 60px);
    line-height: 1.1;
    font-weight: 750;
    letter-spacing: -2.7px;
    padding: 18px 0 16px;
    margin: 0;
}

.km-hero h1 span {
    color: var(--km-violet);
}

.km-hero p {
    max-width: 430px;
    color: #746b86;
    font-size: 15px;
    line-height: 1.8;
    margin: 0;
}

/* Decorative illustration */

.km-art {
    position: relative;
    flex: 0 0 230px;
    height: 224px;
}

.km-halo {
    position: absolute;
    inset: 0;
    background: radial-gradient(
        ellipse,
        #e5daff 0%,
        #f5efff88 50%,
        transparent 70%
    );
}

.km-orbit {
    position: absolute;
    inset: 18px;
    border: 1px solid #dfd4f5;
    border-radius: 50%;
    transform: rotate(-25deg) scaleY(0.7);
}

.km-orbit.two {
    inset: 9px 28px;
    transform: rotate(50deg) scaleY(0.8);
    border-color: #e8ddf9;
}

.km-art-main {
    position: absolute;
    top: 57px;
    left: 66px;
    height: 112px;
    width: 112px;
    border-radius: 31px;
    transform: rotate(-12deg);
    background: linear-gradient(
        145deg,
        #a27aff,
        #6a3ce4
    );
    box-shadow:
        0 20px 35px #7144d32e,
        inset 0 1px 2px #ffffff80;
    color: white;
    display: grid;
    place-items: center;
    font-size: 77px;
}

.km-art-note {
    position: absolute;
    top: 26px;
    right: 6px;
    width: 62px;
    height: 69px;
    transform: rotate(12deg);
    background: #fff;
    border-radius: 14px;
    border: 1px solid #f0e8fa;
    box-shadow: 0 10px 20px #3720540d;
    padding: 14px 12px;
}

.km-art-note i {
    display: block;
    height: 5px;
    background: #c9b5fb;
    border-radius: 3px;
    margin: 5px 0;
}

.km-art-note i:last-child {
    width: 68%;
    background: #e8dffb;
}

.km-art-check {
    position: absolute;
    bottom: 23px;
    left: 30px;
    background: #b3ead7;
    color: #27745e;
    width: 53px;
    height: 53px;
    border: 4px solid #faf9fd;
    border-radius: 17px;
    display: grid;
    place-items: center;
    font-size: 28px;
    transform: rotate(12deg);
}

.km-art-dot {
    position: absolute;
    right: 12px;
    bottom: 40px;
    width: 18px;
    height: 18px;
    background: #ffac9c;
    border-radius: 50%;
    box-shadow: 0 0 0 7px #ffe7df;
}

/* Suggested question cards */

.km-section {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 3px 0 14px;
}

.km-section strong {
    font-size: 14px;
    color: #3d334f;
    font-weight: 650;
}

.km-section span {
    font-size: 11px;
    color: #70647e;
}

[class*="st-key-tile_"] {
    background: #fff;
    border: 1px solid #e8e2f2;
    border-radius: 18px;
    padding: 19px 17px 18px;
    min-height: 176px;
    transition:
        transform 0.18s ease,
        box-shadow 0.18s ease,
        border-color 0.18s ease;
}

[class*="st-key-tile_"]:hover {
    transform: translateY(-3px);
    border-color: #c4aff2;
    box-shadow: 0 12px 27px #4d2d8c0b;
}

[class*="st-key-tile_"] [data-testid="stVerticalBlock"] {
    gap: 9px;
}

[class*="st-key-tile_"] button {
    padding: 0;
    border: 0;
    background: transparent;
    color: #302743;
    min-height: 29px;
    justify-content: flex-start;
    text-align: left;
    box-shadow: none;
}

[class*="st-key-tile_"] button:hover {
    background: transparent;
    color: #7047eb;
}

[class*="st-key-tile_"] button p {
    font-size: 14px;
    font-weight: 650;
    text-align: left;
}

[class*="st-key-tile_"] button > div {
    width: 100%;
}

.km-tile-icon {
    width: 39px;
    height: 39px;
    border-radius: 12px;
    display: grid;
    place-items: center;
    font-size: 21px;
    background: #eee6ff;
    color: #7850d0;
    margin-bottom: 1px;
}

.km-tile-icon.mint {
    background: #def6ed;
    color: #27765e;
}

.km-tile-icon.coral {
    background: #ffebe5;
    color: #c36242;
}

.km-tile-icon.blue {
    background: #e6efff;
    color: #456cbd;
}

.km-tile-description {
    color: #70647e;
    font-size: 12px;
    line-height: 1.65;
    margin: 0;
}

.km-note {
    display: flex;
    align-items: center;
    gap: 13px;
    border: 1px solid #ece6f5;
    border-radius: 14px;
    margin: 23px 0 9px;
    padding: 14px 17px;
    background: #f3effa;
}

.km-note-icon {
    color: #8b65cc;
    font-size: 22px;
}

.km-note p {
    color: #7b708d;
    font-size: 12px;
    margin: 0;
    line-height: 1.6;
}

.km-note strong {
    color: #5d4d74;
    font-weight: 650;
}

/* Conversation */

.km-conversation-title {
    padding: 23px 0 10px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.6px;
    color: #70647e;
}

[data-testid="stChatMessage"] {
    background: #fff;
    border: 1px solid #ece7f3;
    border-radius: 18px;
    padding: 20px;
    margin: 4px 0 13px;
}

[class*="st-key-msg_user_"] [data-testid="stChatMessage"] {
    background: #efe9ff;
    border-color: #e4daf7;
    margin-left: 12%;
    width: 88%;
    box-sizing: border-box;
}

[data-testid="stChatMessageAvatarAssistant"] {
    background: #784ee8;
    color: white;
}

[data-testid="stChatMessageAvatarUser"] {
    background: #ddd0fc;
    color: #6138b0;
}

[data-testid="stChatMessageContent"] p {
    font-size: 15px;
    line-height: 1.8;
}

[data-testid="stChatMessageContent"] {
    min-width: 0;
    overflow-wrap: anywhere;
}

[data-testid="stChatMessage"] [data-testid="stExpander"] {
    margin-top: 9px;
    border: 1px solid #e9e3f4;
    background: #faf8fe;
    border-radius: 11px;
}

[data-testid="stExpander"] summary p {
    font-size: 12px;
    color: #705f8a;
}

/* Message composer */

[data-testid="stBottom"] {
    background: transparent;
}

[data-testid="stBottomBlockContainer"] {
    max-width: 1190px;
    padding: 12px 3.6rem 24px;
    background: linear-gradient(
        0deg,
        #faf9fd 82%,
        #faf9fd00
    );
}

[data-testid="stChatInput"] {
    background: white;
    border: 1px solid #ddd1ef;
    border-radius: 20px;
    box-shadow: 0 7px 28px #49316b0b;
}

[data-testid="stChatInput"]:focus-within {
    border-color: #9675ee;
    box-shadow: 0 0 0 3px #eee7ff;
}

[data-testid="stChatInput"] textarea {
    color: #382d49;
    font-size: 14px;
}

[data-testid="stChatInputSubmitButton"] {
    background: #7549e8;
    color: white;
    border-radius: 12px;
    margin: 5px;
}

[data-testid="stChatInputSubmitButton"]:disabled {
    background: #eee7f9;
    color: #9b86bb;
}

/* Accessibility */

button:focus-visible,
a:focus-visible {
    outline: 3px solid #b48aff !important;
    outline-offset: 3px;
}

button {
    transition:
        background 0.16s ease,
        border-color 0.16s ease;
}

button:disabled {
    cursor: not-allowed;
}

/* Responsive layouts */

@media (max-width: 1100px) {
    [data-testid="stMainBlockContainer"] {
        padding: 2rem 2rem 7rem;
    }

    [data-testid="stBottomBlockContainer"] {
        padding-left: 2rem;
        padding-right: 2rem;
    }

    .km-art {
        flex-basis: 190px;
        transform: scale(0.85);
        transform-origin: right center;
    }

    .km-hero h1 {
        font-size: 44px;
    }
}

@media (max-width: 760px) {
    [data-testid="stMainBlockContainer"] {
        padding: 2.5rem 1.15rem 7rem;
    }

    [data-testid="stBottomBlockContainer"] {
        padding: 12px 1.15rem 20px;
    }

    .km-hero {
        padding: 28px 0;
    }

    .km-hero h1 {
        font-size: 34px;
        letter-spacing: -1.4px;
    }

    .km-art {
        display: none;
    }

    [class*="st-key-tile_"] {
        min-height: 157px;
        padding: 14px 12px;
    }

    .st-key-suggestions [data-testid="stHorizontalBlock"] {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
    }

    .st-key-suggestions [data-testid="stColumn"] {
        width: 100%;
        min-width: 0;
    }

    .km-section span {
        display: none;
    }

    [class*="st-key-msg_user_"] [data-testid="stChatMessage"] {
        margin-left: 4%;
        width: 96%;
    }
}

@media (prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        animation: none !important;
        transition: none !important;
    }

    [class*="st-key-tile_"]:hover {
        transform: none;
    }
}
</style>
""")


# ─────────────────────────────────────────────────────────────
# CONVERSATION STATE
# ─────────────────────────────────────────────────────────────


def new_conversation():
    current = st.session_state.get("km_active")

    if current and not st.session_state.km_chats[current]["messages"]:
        return

    chat_id = uuid.uuid4().hex

    st.session_state.km_chats[chat_id] = {
        "title": "New conversation",
        "messages": [],
    }

    st.session_state.km_active = chat_id


if "km_chats" not in st.session_state:
    st.session_state.km_chats = {}
    st.session_state.km_pending = None
    new_conversation()


def select_conversation(chat_id):
    if not st.session_state.km_pending:
        st.session_state.km_active = chat_id


def queue_question(question, retry_id=None):
    question = question.strip()

    if not question or st.session_state.km_pending:
        return

    chat_id = st.session_state.km_active
    chat = st.session_state.km_chats[chat_id]

    if retry_id:
        chat["messages"] = [
            message for message in chat["messages"] if message["id"] != retry_id
        ]
    else:
        chat["messages"].append(
            {
                "id": uuid.uuid4().hex,
                "role": "user",
                "content": question,
            }
        )

        if chat["title"] == "New conversation":
            chat["title"] = question[:42] + ("…" if len(question) > 42 else "")

    st.session_state.km_pending = {
        "chat_id": chat_id,
        "question": question,
    }


def submit_question():
    queue_question(st.session_state.km_composer)


# ─────────────────────────────────────────────────────────────
# BACKEND CONNECTION
# ─────────────────────────────────────────────────────────────
def ask_company(question):

    if not INTERNAL_API_KEY:
        raise ValueError("API configuration unavailable")

    response = requests.post(
        f"{API_URL}/api/v1/ask",
        headers={
            "X-API-Key": INTERNAL_API_KEY,
            "Content-Type": "application/json",
        },
        json={"question": question},
        timeout=(5, 180),
        allow_redirects=False,
    )

    response.raise_for_status()

    result = response.json()

    if (
        not isinstance(result, dict)
        or not isinstance(result.get("answer"), str)
    ):
        raise ValueError("Invalid answer format")

    if not result["answer"].strip():
        raise ValueError("Empty answer")

    sources = result.get("sources", [])

    if (
        not isinstance(sources, list)
        or any(not isinstance(source, dict) for source in sources)
    ):
        raise ValueError("Invalid source format")

    return result["answer"], sources



# ─────────────────────────────────────────────────────────────
# REFERENCES AND EXPORT
# ─────────────────────────────────────────────────────────────


def source_label(source):
    reference = str(source.get("reference_id", ""))

    prefix = f"[{reference}] " if re.fullmatch(r"S[1-9]\d*", reference) else ""

    name = str(source.get("source", "Company document"))
    page = source.get("page")

    suffix = f" · Page {page}" if page not in (None, "", "N/A", 0) else ""

    return f"{prefix}{name}{suffix}"


def show_sources(sources):
    if not sources:
        return

    with st.expander(
        "Supporting documents",
        icon=":material/description:",
    ):
        for source in sources:
            st.text(source_label(source))


def export_conversation(chat):
    parts = ["# KnowledgeMind conversation", ""]

    for message in chat["messages"]:
        name = "You" if message["role"] == "user" else "KnowledgeMind"

        parts.extend(
            [
                f"## {name}",
                message["content"],
                "",
            ]
        )

        for source in message.get("sources", []):
            parts.append(source_label(source))

        parts.append("")

    return "\n".join(parts)


chat = st.session_state.km_chats[st.session_state.km_active]
busy = st.session_state.km_pending is not None


# ─────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────

with st.sidebar:
    st.html("""
    <div class="km-brand">
        <div class="km-logo" aria-hidden="true">✦</div>
        <div>
            <div class="km-brand-name">KnowledgeMind</div>
            <div class="km-brand-sub">
                YOUR COMPANY COMPANION
            </div>
        </div>
    </div>
    """)

    st.button(
        "New conversation",
        icon=":material/add:",
        key="new_chat",
        width="stretch",
        on_click=new_conversation,
        disabled=busy,
    )

    st.html("""
    <div class="km-side-label">YOUR CONVERSATIONS</div>
    """)

    for chat_id, conversation in reversed(list(st.session_state.km_chats.items())):
        st.button(
            conversation["title"],
            key=f"thread_{chat_id}",
            icon=":material/chat_bubble_outline:",
            width="stretch",
            type=("primary" if chat_id == st.session_state.km_active else "tertiary"),
            on_click=select_conversation,
            args=(chat_id,),
            disabled=busy,
        )

    st.html("""
    <div class="km-side-note">
        Available during this browser session.
    </div>
    """)

    st.divider()

    st.download_button(
        "Download conversation",
        data=export_conversation(chat),
        file_name="knowledgemind-conversation.md",
        mime="text/markdown",
        icon=":material/download:",
        key="export_chat",
        width="stretch",
        disabled=busy or not chat["messages"],
        on_click="ignore",
    )

    st.html("""
    <div class="km-side-card">
        <span class="km-mini-star" aria-hidden="true">✧</span>
        <h3>A little less searching.</h3>
        <p>
            A little more doing. Bring your questions.<br>
            We'll help you find a starting point.
        </p>
    </div>
    <div class="km-side-footer">
        COMPANY KNOWLEDGE. MADE SIMPLE.
    </div>
    """)


# ─────────────────────────────────────────────────────────────
# TOP BAR
# ─────────────────────────────────────────────────────────────

with st.container(key="topbar"):
    title_col, help_col = st.columns(
        [3, 1],
        vertical_alignment="center",
    )

    with title_col:
        st.html("""
        <div class="km-eyebrow">YOUR WORKSPACE</div>
        <div class="km-page-title">Company assistant</div>
        """)

    with help_col:
        with st.popover(
            "How it works",
            icon=":material/help_outline:",
            width="stretch",
        ):
            st.markdown("**A good question is all you need.**")

            st.markdown(
                "Ask about company policies, employee information, "
                "products, or customer support."
            )

            st.markdown(
                "Open **Supporting documents** under an answer to check its references."
            )

            st.markdown(
                "Ask complete questions: earlier messages are "
                "displayed here but aren't sent with the next question."
            )

            st.caption(
                "Conversations last for this browser session. "
                "Download a copy if you want to keep one."
            )


# ─────────────────────────────────────────────────────────────
# WELCOME SCREEN
# ─────────────────────────────────────────────────────────────

if not chat["messages"]:
    st.html("""
    <section class="km-hero">
        <div class="km-hero-copy">
            <span class="km-pill">
                <span aria-hidden="true">✧</span>
                A LITTLE CLARITY FOR YOUR WORKDAY
            </span>

            <h1>
                Your company.<br>
                <span>A conversation away.</span>
            </h1>

            <p>
                Policies, people, products. Find the answers you need<br>
                and get back to what you do best.
            </p>
        </div>

        <div class="km-art" aria-hidden="true">
            <div class="km-halo"></div>
            <div class="km-orbit"></div>
            <div class="km-orbit two"></div>

            <div class="km-art-main">✦</div>

            <div class="km-art-note">
                <i></i>
                <i></i>
                <i></i>
            </div>

            <div class="km-art-check">✓</div>
            <div class="km-art-dot"></div>
        </div>
    </section>

    <div class="km-section">
        <strong>Where would you like to start?</strong>
        <span>Pick a topic or ask your own question</span>
    </div>
    """)

    suggestions = [
        (
            "work",
            "⌂",
            "",
            "Work from home",
            "Make sense of your flexible-work policy.",
            "What is the company work from home policy?",
        ),
        (
            "leave",
            "☀",
            "mint",
            "Leave & benefits",
            "Make room for life outside of work.",
            "How many annual leave days do employees receive?",
        ),
        (
            "products",
            "◇",
            "coral",
            "Products & pricing",
            "Find the right product and what it costs.",
            "What products are available and what are their prices?",
        ),
        (
            "support",
            "♡",
            "blue",
            "Customer support",
            "A helping hand for customer questions.",
            "What are the customer support hours and data export options?",
        ),
    ]

    with st.container(key="suggestions"):
        columns = st.columns(4, gap="small")

        for column, suggestion in zip(columns, suggestions):
            key, symbol, color, title, description, question = suggestion

            with column, st.container(key=f"tile_{key}"):
                st.html(
                    f'<div class="km-tile-icon {color}" '
                    f'aria-hidden="true">{symbol}</div>'
                )

                st.button(
                    f"{title} ↗",
                    key=f"suggest_{key}",
                    width="stretch",
                    on_click=queue_question,
                    args=(question,),
                    disabled=busy,
                )

                st.html(
                    f'<p class="km-tile-description">{html.escape(description)}</p>'
                )

    st.html("""
    <div class="km-note">
        <span class="km-note-icon" aria-hidden="true">▤</span>
        <p>
            <strong>Answers with a place to start.</strong><br>
            Supporting documents help you check the details
            and explore further.
        </p>
    </div>
    """)

else:
    st.html("""
    <div class="km-conversation-title">
        LET’S FIND SOME CLARITY
    </div>
    """)


# ─────────────────────────────────────────────────────────────
# CONVERSATION MESSAGES
# ─────────────────────────────────────────────────────────────

for message in chat["messages"]:
    with st.container(key=f"msg_{message['role']}_{message['id']}"):
        avatar = (
            ":material/person:"
            if message["role"] == "user"
            else ":material/auto_awesome:"
        )

        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(
                message["content"],
                unsafe_allow_html=False,
            )

            show_sources(message.get("sources", []))

            if message.get("failed") and message is chat["messages"][-1]:
                st.button(
                    "Try again",
                    icon=":material/refresh:",
                    key=f"retry_{message['id']}",
                    on_click=queue_question,
                    args=(
                        message["question"],
                        message["id"],
                    ),
                    disabled=busy,
                )


# ─────────────────────────────────────────────────────────────
# MESSAGE INPUT
# ─────────────────────────────────────────────────────────────

st.chat_input(
    "Ask a question about your company…",
    key="km_composer",
    max_chars=2000,
    on_submit=submit_question,
    disabled=busy,
    submit_mode="disable",
)


# ─────────────────────────────────────────────────────────────
# PROCESS ONE PENDING REQUEST
# ─────────────────────────────────────────────────────────────

if busy:
    pending = st.session_state.km_pending

    # Consume the request once to prevent duplicate calls on reruns.
    st.session_state.km_pending = None

    reply = {
        "id": uuid.uuid4().hex,
        "role": "assistant",
        "sources": [],
    }

    with st.chat_message(
        "assistant",
        avatar=":material/auto_awesome:",
    ):
        with st.spinner("Finding a little clarity…"):
            try:
                answer, sources = ask_company(pending["question"])

                reply["content"] = answer
                reply["sources"] = sources

            except (requests.RequestException, ValueError) as error:
                LOGGER.warning(
                    "Company answer failed: %s",
                    type(error).__name__,
                )

                if isinstance(error, requests.Timeout):
                    friendly_message = (
                        "That answer is taking longer than expected. Please try again."
                    )
                else:
                    friendly_message = (
                        "I couldn't finish that answer. Please try again in a moment."
                    )

                reply.update(
                    {
                        "content": friendly_message,
                        "failed": True,
                        "question": pending["question"],
                    }
                )

    st.session_state.km_chats[pending["chat_id"]]["messages"].append(reply)

    st.rerun()
