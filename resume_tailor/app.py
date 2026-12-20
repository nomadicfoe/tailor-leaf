from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

import streamlit as st

from resume_tailor.llm import available
from resume_tailor.pipeline import analyze_job, build_draft, extract_evidence, review, revise
from resume_tailor.rendering import compile_tex, render_template
from resume_tailor.tracker import append_run


st.set_page_config(page_title="Resume Tailor", layout="wide")
st.title("Evidence-first Resume Tailor")
st.caption("Selects relevant evidence for one role, preserves your LaTeX format, reviews the draft, and tracks the result.")

provider_ok, provider_message = available()
st.info(f"LLM provider: {provider_message}. Local Ollama is the default; no API key is needed for a local model.")

job_text = st.text_area("Paste the job description", height=260)
master = st.file_uploader("Upload your master resume (.pdf or .txt)", type=["pdf", "txt"])
template = st.file_uploader("Upload your Overleaf template (.tex)", type=["tex"])
class_file = st.file_uploader("Upload the LaTeX class file used by the template (.cls)", type=["cls"])
focus = st.multiselect("What should be optimized?", ["ATS keyword coverage", "Computer vision", "LLM/RAG", "Edge deployment", "Signal processing", "AWS/cloud", "Research/publications", "Software engineering", "One-page concision"], default=[])
instructions = st.text_area("Optional optimization instructions", placeholder="Example: emphasize edge deployment and model evaluation; keep it to two pages.")

if st.button("Generate targeted resume", type="primary", disabled=not (provider_ok and job_text and master and template)):
    with st.spinner("Analyzing the role and extracting verified evidence..."):
        # Read the uploaded file directly so the app does not depend on a user-specific path.
        source_text = master.getvalue().decode("utf-8", errors="ignore")
        if master.name.endswith(".pdf"):
            from pypdf import PdfReader
            import io
            source_text = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(master.getvalue())).pages)
        job = analyze_job(job_text)
        evidence = extract_evidence(source_text)
        combined_instructions = "; ".join(focus) + (f". {instructions}" if instructions else "")
        draft = build_draft(job, evidence, combined_instructions)
        first_review = review(job, evidence, draft)
        final_draft = revise(job, evidence, draft, first_review, combined_instructions)
        st.session_state.update({"job": job, "evidence": evidence, "draft": final_draft, "review": first_review, "template": template.getvalue().decode("utf-8")})

if "draft" in st.session_state:
    draft = st.session_state["draft"]
    review_result = st.session_state["review"]
    st.subheader("Review")
    c1, c2 = st.columns(2)
    c1.metric("Match score", review_result.overall_score)
    c2.metric("ATS score", review_result.ats_score)
    st.write("**Issues:**", review_result.issues)
    st.write("**Unsupported gaps to avoid fabricating:**", review_result.missing_but_unsupported)
    st.subheader("User optimization")
    st.write("The current draft was revised once using the review. Add a new instruction above and regenerate if you want a different emphasis.")
    st.download_button("Download structured draft", draft.model_dump_json(indent=2), "resume_draft.json", "application/json")
    if st.button("Render LaTeX and add to tracker"):
        out = Path("output")
        out.mkdir(exist_ok=True)
        company_slug = re.sub(r"[^A-Za-z0-9]+", "", st.session_state["job"].company) or "Company"
        file_stem = f"SumanthPaila_{company_slug}_resume"
        tex_path = out / f"{file_stem}.tex"
        # The class file must live beside the generated .tex file for pdflatex/Overleaf.
        if class_file:
            (out / class_file.name).write_bytes(class_file.getvalue())
        elif Path("resume.cls").exists():
            (out / "resume.cls").write_bytes(Path("resume.cls").read_bytes())
        elif Path(__file__).with_name("resume.cls").exists():
            (out / "resume.cls").write_bytes(Path(__file__).with_name("resume.cls").read_bytes())
        tex_path.write_text(render_template(st.session_state["template"], draft.model_dump()), encoding="utf-8")
        try:
            pdf_path = compile_tex(tex_path, out)
            st.success(f"Created {pdf_path}")
        except Exception as exc:
            st.error(f"LaTeX compilation failed: {exc}")
            pdf_path = tex_path
        append_run(out / "resume_tracker.xlsx", {"Date": dt.date.today().isoformat(), "Company": st.session_state["job"].company, "Job Title": st.session_state["job"].title, "Resume Version": "v1-reviewed", "Selected Experience": "; ".join(x.get("company", "") for x in draft.experience), "Selected Projects": "; ".join(x.get("name", "") for x in draft.projects), "Match Score": review_result.overall_score, "ATS Score": review_result.ats_score, "Status": "Reviewed", "Resume Path": str(pdf_path), "Notes": f"Saved as {file_stem}.pdf. One automatic review/revision completed."})
        st.download_button("Download LaTeX", tex_path.read_bytes(), tex_path.name, "text/plain")
        if pdf_path.suffix == ".pdf" and pdf_path.exists():
            st.download_button("Download PDF", pdf_path.read_bytes(), pdf_path.name, "application/pdf")
