from __future__ import annotations

import json
from pathlib import Path

from resume_tailor.llm import complete_json
from resume_tailor.models import Evidence, JobAnalysis, ResumeDraft, Review
from resume_tailor.parsing import split_chunks
from resume_tailor.prompts import DRAFT_SYSTEM, EVIDENCE_SYSTEM, JOB_ANALYZER_SYSTEM, REVIEW_SYSTEM
from resume_tailor.ranking import rank_evidence


def analyze_job(job_text: str) -> JobAnalysis:
    return complete_json(JOB_ANALYZER_SYSTEM, job_text, JobAnalysis)


def extract_evidence(source_text: str) -> list[Evidence]:
    records: list[Evidence] = []
    from pydantic import create_model
    batch_schema = create_model("EvidenceBatch", items=(list[Evidence], []))
    for chunk in split_chunks(source_text):
        payload = complete_json(EVIDENCE_SYSTEM, chunk, batch_schema)
        records.extend(payload.items)
    return records


def build_draft(job: JobAnalysis, evidence: list[Evidence], user_instructions: str = "") -> ResumeDraft:
    ranked = rank_evidence(evidence, job)[:8]
    selected = [{"evidence_index": x.evidence_index, "selected_bullets": x.selected_bullets, "reason": x.reason} for x in ranked]
    prompt = json.dumps({"job": job.model_dump(), "evidence": [x.model_dump() for x in evidence], "ranked_selection": selected, "user_instructions": user_instructions}, indent=2)
    return complete_json(DRAFT_SYSTEM, prompt, ResumeDraft)


def review(job: JobAnalysis, evidence: list[Evidence], draft: ResumeDraft) -> Review:
    prompt = json.dumps({"job": job.model_dump(), "evidence": [x.model_dump() for x in evidence], "draft": draft.model_dump()}, indent=2)
    return complete_json(REVIEW_SYSTEM, prompt, Review)


def revise(job: JobAnalysis, evidence: list[Evidence], draft: ResumeDraft, review_result: Review, user_instructions: str = "") -> ResumeDraft:
    prompt = json.dumps({"job": job.model_dump(), "evidence": [x.model_dump() for x in evidence], "draft": draft.model_dump(), "review": review_result.model_dump(), "user_instructions": user_instructions}, indent=2)
    return complete_json(DRAFT_SYSTEM, "Revise this draft exactly once using the review. Preserve factual support and return the complete revised resume JSON.\n" + prompt, ResumeDraft)
