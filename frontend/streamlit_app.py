"""frontend/streamlit_app.py

Streamlit chat app with Linear design system.
Upload documents, ingest, ask questions, get cited answers.
"""

import os
import sys
from pathlib import Path

import streamlit as st

# Ensure project root is on sys.path for app imports
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.chain import answer_question
from app.ingest import main as _ingest_main  # noqa: F401  (triggered on upload)

# ---- Cloud bootstrap -------------------------------------------------------
# Streamlit Cloud ships no vectorstore (it is gitignored, 143MB). The index
# must be built once on first boot. Locally the store exists, so this is a
# no-op. Cached per-process, so it never rebuilds on every rerun.
BOOTSTRAP_DONE = False


def _ensure_index() -> None:
    global BOOTSTRAP_DONE
    if BOOTSTRAP_DONE:
        return
    vstore = ROOT / "data" / "vectorstore"
    if not (vstore / "chroma.sqlite3").exists():
        with st.spinner("Building the vector index for the first time (one minute)... this happens once."):
            _ingest_main()
    BOOTSTRAP_DONE = True

# Page config - Linear dark theme
st.set_page_config(
    page_title="RAG Copilot",
    page_icon="⬤",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Linear CSS injection
LINEAR_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --marketing-black: #08090a;
    --panel-dark: #0f1011;
    --level3-surface: #191a1b;
    --secondary-surface: #28282c;
    --primary-text: #f7f8f8;
    --secondary-text: #d0d6e0;
    --tertiary-text: #8a8f98;
    --quaternary-text: #62666d;
    --brand-indigo: #5e6ad2;
    --accent-violet: #7170ff;
    --accent-hover: #828fff;
    --border-subtle: rgba(255,255,255,0.05);
    --border-standard: rgba(255,255,255,0.08);
    --card-bg: rgba(255,255,255,0.02);
    --card-border: rgba(255,255,255,0.08);
    --success-emerald: #10b981;
    --focus-shadow: rgba(0,0,0,0.1) 0px 4px 12px;
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--marketing-black) !important;
    color: var(--primary-text) !important;
    font-family: 'Inter', system-ui, -apple-system, Segoe UI, Roboto, sans-serif !important;
    font-feature-settings: "cv01", "ss03" !important;
}

[data-testid="stSidebar"] {
    background: var(--panel-dark) !important;
    border-right: 1px solid var(--border-subtle) !important;
}

[data-testid="stSidebar"] * {
    color: var(--secondary-text) !important;
}

[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
    color: var(--primary-text) !important;
}

.stButton > button {
    background: var(--brand-indigo) !important;
    color: white !important;
    border: none !important;
    border-radius: 6px !important;
    font-weight: 510 !important;
    font-family: 'Inter', sans-serif !important;
    transition: background 0.15s ease !important;
}

.stButton > button:hover {
    background: var(--accent-hover) !important;
}

.stButton > button:focus {
    box-shadow: var(--focus-shadow) !important;
    outline: none !important;
}

.stTextInput > div > div > input {
    background: rgba(255,255,255,0.02) !important;
    color: var(--primary-text) !important;
    border: 1px solid var(--border-standard) !important;
    border-radius: 6px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 16px !important;
}

.stTextInput > div > div > input:focus {
    border-color: var(--accent-violet) !important;
    box-shadow: var(--focus-shadow) !important;
}

.stTextInput > div > div > input::placeholder {
    color: var(--quaternary-text) !important;
}

.stChatMessage {
    background: transparent !important;
}

.stChatMessage[data-testid="stChatMessage-user"] {
    background: transparent !important;
}

.stChatMessage[data-testid="stChatMessage-assistant"] {
    background: transparent !important;
}

[data-testid="stChatMessageContent"] {
    background: var(--card-bg) !important;
    border: 1px solid var(--card-border) !important;
    border-radius: 8px !important;
    padding: 14px 18px !important;
    color: var(--secondary-text) !important;
    font-size: 16px !important;
    line-height: 1.6 !important;
    font-family: 'Inter', sans-serif !important;
    font-feature-settings: "cv01", "ss03" !important;
}

[data-testid="stChatMessage-avatar-user"] {
    background: var(--brand-indigo) !important;
}

[data-testid="stChatMessage-avatar-assistant"] {
    background: var(--secondary-surface) !important;
}

.stMarkdown {
    font-family: 'Inter', sans-serif !important;
    font-feature-settings: "cv01", "ss03" !important;
}

.stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
    font-weight: 400 !important;
    letter-spacing: -0.704px !important;
    color: var(--primary-text) !important;
}

.citation-tag {
    display: inline-block;
    font-size: 12px !important;
    font-weight: 510 !important;
    padding: 4px 10px !important;
    background: transparent !important;
    color: var(--secondary-text) !important;
    border: 1px solid var(--border-standard) !important;
    border-radius: 9999px !important;
    margin: 2px 6px 2px 0 !important;
    font-family: 'Inter', sans-serif !important;
}

.stFileUploader {
    background: var(--card-bg) !important;
    border: 1px solid var(--card-border) !important;
    border-radius: 8px !important;
    padding: 16px !important;
}

.stFileUploader > div {
    color: var(--secondary-text) !important;
}

.stFileUploader button {
    background: var(--brand-indigo) !important;
    color: white !important;
}

.stExpander {
    background: var(--card-bg) !important;
    border: 1px solid var(--card-border) !important;
    border-radius: 8px !important;
}

.stExpander summary {
    color: var(--primary-text) !important;
    font-weight: 510 !important;
}

.doc-item {
    padding: 10px 12px !important;
    border-radius: 6px !important;
    margin-bottom: 4px !important;
    cursor: pointer !important;
    font-size: 15px !important;
    font-weight: 400 !important;
    color: var(--secondary-text) !important;
    transition: background 0.15s ease, color 0.15s ease !important;
}

.doc-item:hover {
    background: var(--card-bg) !important;
    color: var(--primary-text) !important;
}

.doc-item.active {
    background: rgba(94,106,210,0.15) !important;
    color: var(--accent-violet) !important;
    border: 1px solid var(--brand-indigo) !important;
}

.doc-count {
    font-size: 11px !important;
    font-weight: 400 !important;
    color: var(--quaternary-text) !important;
    margin-left: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
}

.upload-section {
    margin-top: 24px !important;
}

.block-container {
    padding-top: 2rem !important;
    padding-bottom: 2rem !important;
}

.stChatInputContainer {
    background: var(--panel-dark) !important;
    border-top: 1px solid var(--border-subtle) !important;
    padding: 20px 32px !important;
}

.stChatInput > div > div > input {
    background: rgba(255,255,255,0.02) !important;
    color: var(--primary-text) !important;
    border: 1px solid var(--border-standard) !important;
    border-radius: 6px !important;
}

.stChatInput > div > div > input:focus {
    border-color: var(--accent-violet) !important;
    box-shadow: var(--focus-shadow) !important;
}
</style>
"""

st.markdown(LINEAR_CSS, unsafe_allow_html=True)


# Document metadata (matches ingest.py corpus)
DOCUMENTS = [
    ("gutenberg-moby-dick.txt", "Moby Dick", 2176),
    ("gutenberg-pride-and-prejudice.txt", "Pride and Prejudice", 1259),
    ("gutenberg-tess-of-durberville.txt", "Tess of the d'Urbervilles", 1461),
    ("gutenberg-dracula.txt", "Dracula", 1539),
    ("gutenberg-frankenstein.txt", "Frankenstein", 749),
    ("gutenberg-great-expectations.txt", "Great Expectations", 1709),
    ("gutenberg-sherlock-adventures.txt", "Sherlock Adventures", 997),
    ("gutenberg-tale-of-two-cities.txt", "A Tale of Two Cities", 1289),
    ("gutenberg-dorian-gray.txt", "The Picture of Dorian Gray", 740),
    ("gutenberg-wuthering-heights.txt", "Wuthering Heights", 1137),
    ("gutenberg-heart-of-darkness.txt", "Heart of Darkness", 862),
    ("gutenberg-alice-wonderland.txt", "Alice in Wonderland", 234),
    ("gutenberg-dr-jekyll-and-mr-hyde.txt", "Dr Jekyll and Mr Hyde", 244),
    ("gutenberg-grimms-fairy-tales.txt", "Grimm's Fairy Tales", 967),
    ("gutenberg-meditations.txt", "Meditations", 492),
    ("gutenberg-the-prince.txt", "The Prince", 509),
]


def sidebar_documents():
    """Render the Linear-style document sidebar."""
    st.sidebar.markdown(
        '<div style="font-size:13px;font-weight:510;letter-spacing:-0.13px;text-transform:uppercase;color:var(--quaternary-text);margin-bottom:16px;">Documents</div>',
        unsafe_allow_html=True,
    )

    # Active doc tracking
    if "active_doc" not in st.session_state:
        st.session_state.active_doc = DOCUMENTS[0][0]

    for fname, title, chunks in DOCUMENTS:
        is_active = st.session_state.active_doc == fname
        active_class = "active" if is_active else ""
        col1, col2 = st.sidebar.columns([5, 1])
        with col1:
            if st.button(
                f"{title}",
                key=f"doc_{fname}",
                use_container_width=True,
                type="secondary" if not is_active else "primary",
            ):
                st.session_state.active_doc = fname
                st.rerun()
        with col2:
            st.markdown(
                f'<span class="doc-count">{chunks:,} chunks</span>',
                unsafe_allow_html=True,
            )

    st.sidebar.markdown("---")

    # Upload section
    st.sidebar.markdown(
        '<div style="font-size:13px;font-weight:510;letter-spacing:-0.13px;text-transform:uppercase;color:var(--quaternary-text);margin-bottom:12px;">Upload</div>',
        unsafe_allow_html=True,
    )
    uploaded = st.sidebar.file_uploader(
        "Add TXT, PDF, DOCX, or PPTX",
        type=["txt", "pdf", "docx", "pptx"],
        label_visibility="collapsed",
    )
    if uploaded:
        if st.sidebar.button("Ingest Document", use_container_width=True):
            with st.spinner("Ingesting into vector store... this takes a minute."):
                save_path = ROOT / "data" / "corpus" / uploaded.name
                save_path.write_bytes(uploaded.getvalue())
                _ingest_main()
            st.sidebar.success(f"Ingested {uploaded.name}. Ask a question about it.")
            st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.caption(f"Total: {sum(c for _, _, c in DOCUMENTS):,} chunks • 16 books")


def main():
    # Header
    st.markdown(
        """
        <div style="padding:20px 32px 0 32px;">
            <h1 style="font-size:32px;font-weight:400;letter-spacing:-0.704px;margin:0 0 4px;font-feature-settings:'cv01','ss03';">RAG Copilot</h1>
            <p style="font-size:15px;font-weight:400;color:var(--tertiary-text);margin:0;letter-spacing:-0.165px;">Ask questions about your documents. Answers include citations.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("citations"):
                cite_html = " ".join(
                    f'<span class="citation-tag">{c}</span>' for c in msg["citations"]
                )
                st.markdown(cite_html, unsafe_allow_html=True)

    # Chat input
    question = st.chat_input("Ask about any document...")
    if question:
        # User message
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        # Assistant response
        with st.chat_message("assistant"):
            with st.spinner("Searching and generating..."):
                result = answer_question(question)
            answer = result["answer"]
            citations = [c["source"] for c in result["citations"]]
            st.markdown(answer)
            if citations:
                cite_html = " ".join(
                    f'<span class="citation-tag">{c}</span>' for c in citations
                )
                st.markdown(cite_html, unsafe_allow_html=True)

        st.session_state.messages.append(
            {"role": "assistant", "content": answer, "citations": citations}
        )


if __name__ == "__main__":
    _ensure_index()
    sidebar_documents()
    main()