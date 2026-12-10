from __future__ import annotations

import os
import uuid
from html import escape
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from src.config import AppConfig
from src.evaluation import compare_question
from src.indexer import IndexStore, SentenceTransformerEmbedder
from src.llm import GroqClient, LLMConfigurationError
from src.orchestrator import run_agentic_query


ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")

AGENT_ORDER = [
    ("supervisor", "Supervisor"),
    ("router", "Router"),
    ("planner", "Planner"),
    ("query_rewriter", "Query Rewriter"),
    ("retriever", "Retriever"),
    ("reranker", "Reranker"),
    ("grader", "Grader"),
    ("generator", "Generator"),
    ("verifier", "Verifier"),
]
SUPPORTED_SOURCE_SUFFIXES = {".pdf", ".txt", ".md"}


def supported_files(directory: Path) -> list[Path]:
    if not directory.exists():
        return []
    return sorted(path for path in directory.glob("*") if path.is_file() and path.suffix.lower() in SUPPORTED_SOURCE_SUFFIXES)


def render_agent_animation(placeholder, events, active_agent="", route="", verification="", finished=False):
    latest = {event.agent: event for event in events}
    cards = []
    for key, label in AGENT_ORDER:
        event = latest.get(key)
        if key == active_agent:
            status_class, icon, detail = "running", "↻", "working now"
        elif event and event.status == "success":
            status_class, icon, detail = "done", "✓", event.summary
        elif event:
            status_class, icon, detail = "error", "!", event.error or "failed"
        else:
            status_class, icon, detail = "pending", "·", "queued"
        cards.append(
            f'<div class="agent-card {status_class}">'
            f'<div class="agent-icon">{icon}</div>'
            f'<div class="agent-copy"><div class="agent-name">{escape(label)}</div>'
            f'<div class="agent-detail">{escape(detail[:120])}</div></div></div>'
        )
    completed = sum(1 for event in latest.values() if event.status == "success")
    progress = min(100, int((completed / len(AGENT_ORDER)) * 100))
    if finished:
        heading = "Agent workflow complete"
        pulse_class = "complete"
    elif active_agent:
        heading = f"{active_agent.replace('_', ' ').title()} is working"
        pulse_class = "live"
    else:
        heading = "Agents are coordinating"
        pulse_class = "live"
    footer = ""
    if route:
        footer = f'<div class="agent-footer">Route: <b>{escape(route)}</b> · Verification: <b>{escape(verification or "pending")}</b></div>'
    placeholder.markdown(
        f"""
        <style>
        .agent-stage {{ background: linear-gradient(135deg,#101827,#17243a); border:1px solid #2d4668; border-radius:16px; padding:16px; margin:10px 0 18px; color:#e8f1ff; box-shadow:0 8px 30px rgba(15,35,65,.22); }}
        .agent-heading {{ display:flex; align-items:center; gap:10px; font-weight:700; margin-bottom:12px; }}
        .agent-orb {{ width:12px; height:12px; border-radius:50%; background:#54d6ff; box-shadow:0 0 0 0 rgba(84,214,255,.65); }}
        .agent-orb.live {{ animation: agentPulse 1.35s infinite; }}
        .agent-orb.complete {{ background:#67e8a5; }}
        .agent-progress {{ height:5px; background:#26364e; border-radius:9px; overflow:hidden; margin-bottom:14px; }}
        .agent-progress-bar {{ height:100%; width:{progress}%; background:linear-gradient(90deg,#54d6ff,#8b7cff,#67e8a5); transition:width .35s ease; }}
        .agent-grid {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:8px; }}
        .agent-card {{ display:flex; gap:8px; align-items:center; min-height:48px; padding:8px 10px; border-radius:11px; background:#1b2940; border:1px solid #2b3d59; }}
        .agent-card.running {{ border-color:#54d6ff; background:#16384d; animation: agentGlow 1.3s ease-in-out infinite; }}
        .agent-card.done {{ border-color:#3f8f75; }}
        .agent-card.error {{ border-color:#d66b70; background:#40232d; }}
        .agent-icon {{ width:24px; height:24px; display:grid; place-items:center; border-radius:50%; background:#2b3d59; color:#bcd1ee; font-weight:800; }}
        .running .agent-icon {{ color:#54d6ff; animation: agentSpin 1s linear infinite; }}
        .done .agent-icon {{ color:#67e8a5; }}
        .error .agent-icon {{ color:#ff9b9f; }}
        .agent-name {{ font-size:.86rem; font-weight:700; }}
        .agent-detail {{ color:#9fb3cf; font-size:.68rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:170px; }}
        .agent-footer {{ color:#a9bcda; font-size:.78rem; margin-top:13px; }}
        @keyframes agentPulse {{ 0%,100% {{ box-shadow:0 0 0 0 rgba(84,214,255,.55); }} 50% {{ box-shadow:0 0 0 8px rgba(84,214,255,0); }} }}
        @keyframes agentGlow {{ 0%,100% {{ box-shadow:0 0 0 rgba(84,214,255,0); }} 50% {{ box-shadow:0 0 18px rgba(84,214,255,.22); }} }}
        @keyframes agentSpin {{ from {{ transform:rotate(0deg); }} to {{ transform:rotate(360deg); }} }}
        @media (max-width: 760px) {{ .agent-grid {{ grid-template-columns:repeat(2,minmax(0,1fr)); }} }}
        </style>
        <div class="agent-stage">
          <div class="agent-heading"><span class="agent-orb {pulse_class}"></span>{escape(heading)}</div>
          <div class="agent-progress"><div class="agent-progress-bar"></div></div>
          <div class="agent-grid">{''.join(cards)}</div>
          {footer}
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource(show_spinner=False)
def get_embedder(model_name: str):
    return SentenceTransformerEmbedder(model_name)


def get_index() -> IndexStore:
    if "index_store" not in st.session_state:
        cfg = AppConfig.from_env(ROOT)
        try:
            embedder = get_embedder(cfg.embedding_model)
        except Exception as exc:
            st.session_state["embedder_error"] = str(exc)
            embedder = None
        st.session_state["index_store"] = IndexStore(cfg.index_dir, embedder=embedder)
        st.session_state["index_store"].load()
    return st.session_state["index_store"]


def get_llm() -> GroqClient:
    if "llm_client" not in st.session_state:
        st.session_state["llm_client"] = GroqClient(
            api_key=os.getenv("GROQ_API_KEY"),
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        )
    return st.session_state["llm_client"]


def main() -> None:
    st.set_page_config(page_title="Agentic RAG", layout="wide")
    st.title("Solo Agentic RAG")
    st.caption("Nine-agent retrieval workflow for programming documentation")

    index = get_index()
    tabs = st.tabs(
        [
            "Knowledge Base",
            "Chat",
            "Sources",
            "Agent Activity",
            "Retrieval Settings",
            "Evaluation",
        ]
    )

    with tabs[0]:
        st.header("Knowledge Base")
        uploaded = st.file_uploader("Upload PDF, TXT, or Markdown files", accept_multiple_files=True, type=["pdf", "txt", "md"])
        if uploaded:
            upload_dir = ROOT / "data" / "uploads"
            upload_dir.mkdir(parents=True, exist_ok=True)
            for item in uploaded:
                (upload_dir / item.name).write_bytes(item.getbuffer())
            upload_signature = tuple(sorted((item.name, item.size) for item in uploaded))
            st.success(f"Saved {len(uploaded)} file(s) to data/uploads.")
            if st.session_state.get("indexed_upload_signature") != upload_signature:
                if index.embedder is None:
                    st.warning("Files are saved, but the embedding model is unavailable. Install requirements.txt, restart, then rebuild the index.")
                else:
                    all_sources = supported_files(ROOT / "data" / "docs") + supported_files(ROOT / "data" / "uploads")
                    try:
                        with st.spinner("New upload detected: building the local vector index..."):
                            stats = index.build(all_sources, 800, 120)
                        st.session_state["indexed_upload_signature"] = upload_signature
                        st.success(f"Indexed automatically: {stats['documents']} documents and {stats['chunks']} chunks. Saved data/index/vectors.npy and metadata.json.")
                    except Exception as exc:
                        st.error(f"Upload saved, but automatic indexing failed: {exc}")

        col1, col2 = st.columns(2)
        with col1:
            chunk_size = st.number_input("Chunk size", min_value=200, max_value=4000, value=800, step=50)
            overlap = st.number_input("Chunk overlap", min_value=0, max_value=1000, value=120, step=10)
        with col2:
            sources = supported_files(ROOT / "data" / "docs") + supported_files(ROOT / "data" / "uploads")
            st.write(f"Available source files: {len(sources)}")
            if st.button("Build / rebuild index", type="primary"):
                if index.embedder is None:
                    st.error("Embedding model is unavailable. Install requirements and restart the app.")
                elif not sources:
                    st.warning("Add at least one PDF, TXT, or Markdown file first.")
                else:
                    try:
                        with st.spinner("Extracting, chunking, embedding, and saving index..."):
                            stats = index.build(sources, int(chunk_size), int(overlap))
                        st.success(f"Indexed {stats['documents']} documents and {stats['chunks']} chunks.")
                    except Exception as exc:
                        st.error(f"Indexing failed: {exc}")

        st.metric("Indexed documents", len(index.documents))
        st.metric("Indexed chunks", len(index.chunks))
        if index.documents:
            st.dataframe(index.document_rows(), use_container_width=True)
            choices = {f"{doc['name']} ({doc_id})": doc_id for doc_id, doc in index.documents.items()}
            selected = st.selectbox("Remove an indexed document", list(choices))
            if st.button("Remove selected document"):
                index.remove_document(choices[selected])
                st.success("Document removed from the local index.")
                st.rerun()
        if st.session_state.get("embedder_error"):
            st.info(f"Embedding model status: {st.session_state['embedder_error']}")

    with tabs[1]:
        st.header("Chat")
        if "conversation_id" not in st.session_state:
            st.session_state["conversation_id"] = str(uuid.uuid4())
        if "chat_messages" not in st.session_state:
            st.session_state["chat_messages"] = []
        for message in st.session_state["chat_messages"]:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        previous_result = st.session_state.get("last_result")
        if previous_result:
            render_agent_animation(
                st.empty(),
                previous_result.events,
                route=previous_result.route,
                verification=previous_result.verification_status,
                finished=True,
            )

        if st.button("New conversation"):
            st.session_state["conversation_id"] = str(uuid.uuid4())
            st.session_state["chat_messages"] = []
            st.session_state.pop("last_result", None)
            st.session_state.pop("last_question", None)
            st.rerun()

        question = st.chat_input("Ask about the indexed documentation")
        if question:
            st.session_state["chat_messages"].append({"role": "user", "content": question})
            st.session_state["last_question"] = question
            activity_placeholder = st.empty()

            def on_agent_update(state):
                render_agent_animation(
                    activity_placeholder,
                    state.events,
                    active_agent=state.active_agent,
                    route=state.route,
                    verification=state.verification_status,
                )

            render_agent_animation(activity_placeholder, [], active_agent="supervisor")
            try:
                settings = st.session_state.get("retrieval_settings", {})
                from src.models import RetrievalConfig
                result = run_agentic_query(
                    question=question,
                    index=index,
                    llm=get_llm(),
                    conversation_id=st.session_state["conversation_id"],
                    history=st.session_state["chat_messages"][:-1],
                    retrieval_config=RetrievalConfig(
                        top_k=int(settings.get("top_k", 5)),
                        mode=settings.get("mode", "hybrid"),
                        alpha=float(settings.get("alpha", 0.65)),
                        chunk_size=int(settings.get("chunk_size", 800)),
                        overlap=int(settings.get("overlap", 120)),
                    ),
                    event_callback=on_agent_update,
                )
                render_agent_animation(
                    activity_placeholder,
                    result.events,
                    route=result.route,
                    verification=result.verification_status,
                    finished=True,
                )
                st.session_state["last_result"] = result
                st.session_state["chat_messages"].append({"role": "assistant", "content": result.answer})
                st.rerun()
            except LLMConfigurationError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Request failed: {exc}")

    with tabs[2]:
        st.header("Sources")
        result = st.session_state.get("last_result")
        comparison = st.session_state.get("evaluation_report")
        comparison_result = comparison.get("agentic_result") if comparison else None
        source_citations = result.citations if result and result.citations else (comparison_result.citations if comparison_result else [])
        if not source_citations:
            st.info("Citations from the latest answer will appear here.")
        else:
            for citation in source_citations:
                cited_label = "cited" if citation.get("cited_in_answer") else "accepted evidence"
                with st.expander(f"{citation['document']} · {citation['chunk_id']} · page {citation.get('page', 'n/a')} · {cited_label}"):
                    if citation.get("cited_in_answer"):
                        st.success("This chunk is explicitly cited in the answer.")
                    else:
                        st.info("This chunk was accepted as supporting evidence, but its ID was not repeated verbatim by the model.")
                    st.write(citation["excerpt"])

    with tabs[3]:
        st.header("Agent Activity")
        result = st.session_state.get("last_result")
        if not result:
            st.info("Agent execution events from the latest answer will appear here.")
        else:
            st.dataframe([event.to_dict() for event in result.events], use_container_width=True)

    with tabs[4]:
        st.header("Retrieval Settings")
        current = st.session_state.get("retrieval_settings", {"top_k": 5, "mode": "hybrid", "alpha": 0.65, "chunk_size": 800, "overlap": 120})
        current["top_k"] = st.number_input("Top-K", min_value=1, max_value=20, value=int(current["top_k"]))
        current["mode"] = st.selectbox("Retrieval mode", ["semantic", "keyword", "hybrid"], index=["semantic", "keyword", "hybrid"].index(current["mode"]))
        current["alpha"] = st.slider("Hybrid semantic weight", 0.0, 1.0, float(current["alpha"]))
        current["chunk_size"] = st.number_input("Chunk size", min_value=200, max_value=4000, value=int(current["chunk_size"]), key="settings_chunk")
        current["overlap"] = st.number_input("Overlap", min_value=0, max_value=1000, value=int(current["overlap"]), key="settings_overlap")
        st.session_state["retrieval_settings"] = current
        st.caption("Changing chunk size or overlap requires rebuilding the index.")

    with tabs[5]:
        st.header("Evaluation")
        comparison_question = st.text_area(
            "Question to compare",
            value=st.session_state.get("last_question", ""),
            key="comparison_question",
            placeholder="Ask a question in Chat first, or enter one here.",
        )
        st.caption("This compares only the question above. It does not run the batch evaluation dataset.")
        with st.form("evaluation_form", clear_on_submit=False):
            run_evaluation_now = st.form_submit_button("Compare the three modes", type="primary")
        if run_evaluation_now:
            if not comparison_question.strip():
                st.warning("Enter a question or ask one in Chat first.")
            else:
                try:
                    st.session_state["evaluation_running"] = True
                    settings = st.session_state.get("retrieval_settings", {})
                    from src.models import RetrievalConfig
                    with st.spinner("Running direct LLM, traditional RAG, and agentic RAG..."):
                        report = compare_question(
                            index,
                            get_llm(),
                            comparison_question.strip(),
                            RetrievalConfig(
                                top_k=int(settings.get("top_k", 5)),
                                mode=settings.get("mode", "hybrid"),
                                alpha=float(settings.get("alpha", 0.65)),
                            ),
                        )
                    st.session_state["evaluation_report"] = report
                except Exception as exc:
                    st.error(f"Evaluation failed: {exc}")
                finally:
                    st.session_state["evaluation_running"] = False
        report = st.session_state.get("evaluation_report")
        if report:
            st.write(f"Compared question: {report['question']}")
            st.dataframe(report["summary"], use_container_width=True)
            st.subheader("Answers")
            for row in report["rows"]:
                with st.expander(row["mode"]):
                    st.write(row["answer"])


if __name__ == "__main__":
    main()
