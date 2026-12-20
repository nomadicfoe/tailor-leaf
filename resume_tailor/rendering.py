from __future__ import annotations

import re
import subprocess
from pathlib import Path


def latex_escape(text: str) -> str:
    replacements = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(replacements.get(ch, ch) for ch in text)


def bullets(items: list[str]) -> str:
    return "\\begin{itemize}\\setlength\\itemsep{-0.2em}\n" + "\n".join(f"  \\item {latex_escape(x)}" for x in items) + "\n\\end{itemize}"


def render_template(template: str, draft: dict) -> str:
    summary = latex_escape(draft["summary"])
    skills = "\n".join(f"{latex_escape(k)} & {latex_escape(v)} \\\\" for k, v in draft["skills"].items())
    experience = []
    for e in draft.get("experience", []):
        experience.append(f"\\textbf{{{latex_escape(e.get('company',''))}}} \\hfill {{{latex_escape(e.get('dates',''))}}} \\\\\n\\textit{{{latex_escape(e.get('title',''))}}} \\hfill {{{latex_escape(e.get('location',''))}}}\\vspace{{-1.0em}} \\\\\n{bullets(e.get('bullets', []))}\\vspace{{0.2em}}")
    projects = []
    for p in draft.get("projects", []):
        projects.append(f"\\textbf{{{latex_escape(p.get('name',''))}}} \\hfill {{{latex_escape(p.get('technologies',''))}}}\\vspace{{-1.0em}} \\\\\n{bullets(p.get('bullets', []))}\\vspace{{0.2em}}")
    replacements = {
        "Summary": summary,
        "Skills": "\\begin{tabular}{ @{} >{\\bfseries}l @{}\\hspace{1ex} l }\n" + skills + "\n\\end{tabular}",
        "Experience": "\n\n".join(experience),
        "Projects": "\n\n".join(projects),
    }
    result = template
    for section, body in replacements.items():
        pattern = rf"(\\begin\{{rSection\}}\{{{re.escape(section)}\}})(.*?)(\\end\{{rSection\}})"
        result, n = re.subn(pattern, lambda m: m.group(1) + "\n\n" + body + "\n\n" + m.group(3), result, flags=re.S)
        if n == 0:
            raise ValueError(f"Template section not found: {section}")
    if draft.get("publications"):
        publication_body = "\\begin{itemize}\\setlength\\itemsep{-0.2em}\n" + "\n".join(f"  \\item {latex_escape(x)}" for x in draft["publications"]) + "\n\\end{itemize}"
        pattern = r"(\\begin\{rSection\}\{Publications\})(.*?)(\\end\{rSection\})"
        result = re.sub(pattern, lambda m: m.group(1) + "\n\n" + publication_body + "\n\n" + m.group(3), result, flags=re.S)
    return result


def compile_tex(tex_path: Path, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={output_dir}", str(tex_path)], check=True, cwd=tex_path.parent, capture_output=True, text=True)
    return output_dir / f"{tex_path.stem}.pdf"
