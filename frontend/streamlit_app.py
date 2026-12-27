import os

import pandas as pd
import requests
import streamlit as st


API_URL = os.getenv("PERFORMANCE_AI_API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Performance AI Assistant",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Manrope', sans-serif; }
    [data-testid="stAppViewContainer"] { background: radial-gradient(circle at 75% 0%, #18254a 0%, #0b1020 38%, #080b16 100%); color: #edf2ff; }
    [data-testid="stSidebar"] { background: #0c1224; border-right: 1px solid #202a46; }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stToolbar"] { visibility: hidden; }
    h1,h2,h3 { color:#f7f9ff !important; letter-spacing:-.03em; }
    p, label, small { color:#aeb9d4; }
    .hero { padding:32px 36px; border:1px solid #29365a; border-radius:22px; background:linear-gradient(135deg,rgba(99,102,241,.24),rgba(14,165,233,.08)); margin-bottom:24px; }
    .hero h1 { margin:0 0 8px 0; }
    .hero p { max-width:760px; font-size:16px; margin:0; }
    .card { border:1px solid #273251; background:rgba(17,24,43,.88); border-radius:16px; padding:18px; height:100%; }
    .card h3 { margin:0 0 8px 0; font-size:17px; }
    .card p { margin:0; font-size:13px; line-height:1.55; }
    [data-testid="stMetric"] { background:#11182d; border:1px solid #29365a; border-radius:14px; padding:16px; }
    [data-testid="stChatMessage"] { background:#11182d; border:1px solid #253150; border-radius:14px; }
    .stButton>button { border-radius:10px; border:1px solid #5363a3; background:#5666d8; color:white; font-weight:600; }
    .stTextInput>div>div>input, .stTextArea>div>div>textarea { background:#10172b; color:#f7f9ff; border-radius:10px; }
    </style>
    """,
    unsafe_allow_html=True,
)


def api_post(path: str, json=None, files=None):
    response = requests.post(f"{API_URL}{path}", json=json, files=files, timeout=120)
    if not response.ok:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise RuntimeError(str(detail))
    return response.json()


def api_get(path: str, timeout: float = 10):
    response = requests.get(f"{API_URL}{path}", timeout=timeout)
    response.raise_for_status()
    return response.json()


if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "activity" not in st.session_state:
    st.session_state.activity = []


with st.sidebar:
    st.markdown("## ⚡ Performance AI")
    st.caption("Local intelligence for performance engineering")
    section = st.radio(
        "Workspace",
        ["Dashboard", "AI Chatbot", "Knowledge Base", "Report Analyzer", "Report Comparison", "About"],
        label_visibility="collapsed",
    )
    st.divider()
    try:
        health = api_get("/health", timeout=3)
        ollama_status = "Connected"
    except (requests.RequestException, RuntimeError):
        health = {}
        ollama_status = "Unavailable"
    st.caption("SYSTEM STATUS")
    st.write(f"**Backend:** {'Online' if health else 'Offline'}")
    st.write(f"**Ollama:** {ollama_status}")
    st.caption("Local • Private • Ollama powered")


if section == "Dashboard":
    st.markdown(
        '<div class="hero"><h1>Performance intelligence workspace</h1>'
        '<p>Explore concepts, retrieve answers from documents, and analyze execution results with a private local AI stack.</p></div>',
        unsafe_allow_html=True,
    )
    try:
        documents = api_get("/documents")
        backend_status = "Online"
    except (requests.RequestException, RuntimeError):
        documents = {"documents": [], "chunk_count": 0}
        backend_status = "Offline"

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Documents", len(documents["documents"]))
    c2.metric("Indexed chunks", documents["chunk_count"])
    c3.metric("Questions asked", len([a for a in st.session_state.activity if a["type"] == "question"]))
    c4.metric("Backend", backend_status)

    st.markdown("### Workspace")
    a, b, c = st.columns(3)
    with a:
        st.markdown('<div class="card"><h3>AI Assistant</h3><p>Ask about load, stress, percentiles, pacing, Little’s Law, bottlenecks, and test lifecycle.</p></div>', unsafe_allow_html=True)
    with b:
        st.markdown('<div class="card"><h3>Document RAG</h3><p>Index PDF/TXT sources and ground answers in uploaded performance plans or reports.</p></div>', unsafe_allow_html=True)
    with c:
        st.markdown('<div class="card"><h3>Report Analysis</h3><p>Upload CSV executions for deterministic metric summaries, trends, and potential issue signals.</p></div>', unsafe_allow_html=True)

    st.markdown("### Recent activity")
    if st.session_state.activity:
        for item in reversed(st.session_state.activity[-8:]):
            st.caption(f"{item['type'].title()} • {item['text']}")
    else:
        st.caption("No activity yet. Ask a question or upload a report.")


elif section == "AI Chatbot":
    st.markdown('<div class="hero"><h1>Performance AI Assistant</h1><p>Ask in plain language. Answers are grounded in performance-testing knowledge and clearly indicate when evidence is missing.</p></div>', unsafe_allow_html=True)
    if not st.session_state.chat_history:
        st.markdown("#### Suggested questions")
        suggestions = ["Explain Little's Law with an example", "What is the difference between load and stress testing?", "How should I investigate increasing response time?", "Explain 95th percentile"]
        cols = st.columns(2)
        for i, suggestion in enumerate(suggestions):
            if cols[i % 2].button(suggestion, use_container_width=True):
                st.session_state.pending_prompt = suggestion

    for role, message in st.session_state.chat_history:
        with st.chat_message(role):
            st.markdown(message)

    @st.fragment(run_every="1s")
    def chat_job_status():
        job_id = st.session_state.get("chat_job_id")
        if not job_id:
            return
        try:
            job = api_get(f"/jobs/{job_id}")
        except requests.RequestException as exc:
            st.error(str(exc))
            return
        if job["status"] == "running":
            st.info("Assistant is working...")
            if st.button("Stop response", key=f"stop-chat-{job_id}", type="secondary"):
                requests.post(f"{API_URL}/jobs/{job_id}/cancel", timeout=10)
                st.session_state.chat_job_cancelled = True
                st.rerun()
        elif job["status"] == "cancelled":
            st.warning("Response stopped.")
            st.session_state.pop("chat_job_id", None)
        elif job["status"] == "failed":
            st.error(job.get("error", "The response failed."))
            st.session_state.pop("chat_job_id", None)
        elif job["status"] == "completed":
            answer = job["answer"]
            if job.get("source"):
                answer += f"\n\n<small>Source: {job['source']}</small>"
            st.session_state.chat_history.append(("assistant", answer))
            st.session_state.pop("chat_job_id", None)
            st.rerun()

    chat_job_status()

    prompt = st.session_state.pop("pending_prompt", None) or (
        None if st.session_state.get("chat_job_id") else st.chat_input("Ask a performance-testing question...")
    )
    if prompt:
        st.session_state.chat_history.append(("user", prompt))
        st.session_state.activity.append({"type": "question", "text": prompt[:80]})
        try:
            response = requests.post(
                f"{API_URL}/chat/jobs",
                json={"question": prompt},
                timeout=10,
            )
            response.raise_for_status()
            st.session_state.chat_job_id = response.json()["job_id"]
            st.rerun()
        except Exception as exc:
            st.error(f"I couldn't start the assistant: {exc}")


elif section == "Knowledge Base":
    st.markdown('<div class="hero"><h1>Knowledge Base</h1><p>Upload plans, guides, reports, or PDF/TXT documents and ask document-grounded questions.</p></div>', unsafe_allow_html=True)
    uploads = st.file_uploader("Add PDF or TXT documents", type=["pdf", "txt"], accept_multiple_files=True)
    if st.button("Upload & index", type="primary") and uploads:
        files = [("files", (item.name, item.getvalue(), item.type or "application/octet-stream")) for item in uploads]
        try:
            response = requests.post(f"{API_URL}/upload/jobs", files=files, timeout=120)
            response.raise_for_status()
            st.session_state.activity.append({"type": "upload", "text": ", ".join(i.name for i in uploads)})
            st.session_state.upload_job_id = response.json()["job_id"]
            st.rerun()
        except Exception as exc:
            st.error(str(exc))

    @st.fragment(run_every="1s")
    def upload_job_status():
        job_id = st.session_state.get("upload_job_id")
        if not job_id:
            return
        try:
            job = api_get(f"/jobs/{job_id}")
        except requests.RequestException as exc:
            st.error(str(exc))
            return
        if job["status"] == "running":
            st.info(job.get("progress", "Processing documents..."))
            if st.button("Stop indexing", key=f"stop-upload-{job_id}", type="secondary"):
                requests.post(f"{API_URL}/jobs/{job_id}/cancel", timeout=10)
                st.rerun()
        elif job["status"] == "cancelled":
            st.warning("Document indexing stopped.")
            st.session_state.pop("upload_job_id", None)
        elif job["status"] == "failed":
            st.error(job.get("error", "Indexing failed."))
            st.session_state.pop("upload_job_id", None)
        elif job["status"] == "completed":
            st.success(
                f"Indexed {job.get('indexed_chunks', 0)} chunk(s) from "
                + ", ".join(job.get("documents", []))
            )
            st.session_state.pop("upload_job_id", None)

    upload_job_status()

    try:
        indexed = api_get("/documents")
        st.caption(f"{len(indexed['documents'])} document(s) • {indexed['chunk_count']} indexed chunks")
    except requests.RequestException:
        st.warning("Backend is unavailable.")

    question = st.text_input("Ask about your indexed documents")
    if st.button("Ask knowledge base") and question:
        with st.spinner("Retrieving relevant passages..."):
            try:
                result = api_post("/ask-document", json={"question": question})
                st.markdown("### Answer")
                st.write(result["answer"])
                if result.get("sources"):
                    st.caption("Sources: " + ", ".join(result["sources"]))
                st.session_state.activity.append({"type": "question", "text": question[:80]})
            except Exception as exc:
                st.error(str(exc))


elif section == "Report Analyzer":
    st.title("Report Analyzer")
    st.caption("Upload one CSV execution report for deterministic metric summaries and trend signals.")
    report = st.file_uploader("Performance report (CSV)", type=["csv"])
    if report and st.button("Analyze report", type="primary"):
        try:
            response = requests.post(f"{API_URL}/analyze-report", files={"file": (report.name, report.getvalue(), "text/csv")}, timeout=120)
            response.raise_for_status()
            result = response.json()
            st.session_state.activity.append({"type": "analysis", "text": report.name})
            st.markdown("### Metric summary")
            if result["summary"]:
                st.dataframe(pd.DataFrame(result["summary"]).T, use_container_width=True)
            else:
                st.info("No recognized supported metric columns were found.")
            if result["potential_issues"]:
                st.markdown("### Potential issue signals")
                for issue in result["potential_issues"]:
                    st.warning(issue)
            for metric, values in result["trends"].items():
                st.markdown(f"### {metric.replace('_', ' ').title()} trend")
                st.line_chart(pd.DataFrame({metric: values}))
        except Exception as exc:
            st.error(str(exc))


elif section == "Report Comparison":
    st.title("Report Comparison")
    c1, c2 = st.columns(2)
    baseline = c1.file_uploader("Baseline CSV", type=["csv"], key="baseline")
    current = c2.file_uploader("Current CSV", type=["csv"], key="current")
    if st.button("Compare reports", type="primary") and baseline and current:
        try:
            response = requests.post(
                f"{API_URL}/compare-reports",
                files={"baseline": (baseline.name, baseline.getvalue(), "text/csv"),
                       "current": (current.name, current.getvalue(), "text/csv")},
                timeout=120,
            )
            response.raise_for_status()
            result = response.json()
            st.markdown("### Comparison")
            st.dataframe(pd.DataFrame(result["comparisons"]).T, use_container_width=True)
            m1, m2 = st.columns(2)
            m1.success("Improved: " + (", ".join(result["improved"]) or "None"))
            m2.error("Degraded: " + (", ".join(result["degraded"]) or "None"))
            if result.get("ai_summary"):
                st.markdown("### AI summary")
                st.write(result["ai_summary"])
        except Exception as exc:
            st.error(str(exc))


else:
    st.markdown('<div class="hero"><h1>About Performance AI</h1><p>A local-first assistant for performance testers, combining LLM knowledge, RAG, and deterministic report calculations.</p></div>', unsafe_allow_html=True)
    st.markdown("### Technology")
    st.write("Python • FastAPI • Streamlit • Ollama • Sentence Transformers • ChromaDB • Pandas")
    st.info("The model is not fine-tuned. Reliability comes from grounded prompts, curated answers for common concepts, retrieved document context, and deterministic report calculations.")
