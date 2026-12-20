# Resume Tailor

An evidence-first resume tailoring tool for selecting the most relevant experiences and projects for a job description, rendering them into an Overleaf template, reviewing the result, and tracking each version in Excel.

## Design goals

- Select only relevant projects and bullets; never dump the entire master resume into every application.
- Treat the master resume as the source of truth.
- Never invent a skill, metric, employer, framework, or achievement.
- Use deterministic keyword/relevance scoring before asking an LLM to write.
- Run one recruiter/ATS review and one automatic revision.
- Let the user provide final optimization instructions.
- Keep the LLM provider replaceable.

## Low-cost model options

1. **Ollama locally**: default; no per-request API cost. Start Ollama and install a local model, then set `LLM_PROVIDER=ollama`.
2. **OpenRouter**: set `LLM_PROVIDER=openrouter` and provide `OPENROUTER_API_KEY`. Use a currently available `:free` model or a small paid model.
3. **Gemini**: supported through the same OpenAI-compatible adapter only if you add a compatible endpoint later; the code intentionally does not depend on a single vendor.

The deterministic ranker still works without an LLM. The LLM is used for structured extraction, natural-language rewriting, and review.

## Run

```bash
cd resume-tailor-tool
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run resume_tailor/app.py
```

For local Ollama:

```bash
ollama serve
ollama pull gemma4:e2b
export LLM_PROVIDER=ollama
export LLM_MODEL=gemma4:e2b
```

For OpenRouter:

```bash
export LLM_PROVIDER=openrouter
export OPENROUTER_API_KEY=your_key
export LLM_MODEL=openrouter/free
```

## Template contract

The app accepts a normal `.tex` file and, if needed, a matching `.cls` file. It places the class file beside the generated `.tex` before compiling. It replaces the bodies of these sections when present:

Generated files use the naming convention `SumanthPaila_CompanyName_resume.pdf`, with a matching `.tex` filename. For example: `SumanthPaila_Micron_resume.pdf`.

```latex
\begin{rSection}{Summary}
...
\end{rSection}
\begin{rSection}{Skills}
...
\end{rSection}
\begin{rSection}{Experience}
...
\end{rSection}
\begin{rSection}{Projects}
...
\end{rSection}
```

This preserves your existing class, geometry, fonts, section styling, and header. If a template uses a different structure, add a small adapter in `rendering.py` rather than allowing the LLM to rewrite the whole LaTeX document.

## Important limitation

The tool can identify gaps and recommend changes, but it must not fill gaps with unsupported claims. For the Micron role, it should surface—but not fabricate—experience with AI security, adversarial testing, agentic frameworks, SageMaker, Bedrock, or Greengrass.
