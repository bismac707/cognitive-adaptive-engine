import random
from pathlib import Path
from typing import Dict, List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from backend.bkt_engine import BayesianKnowledgeTracer
from backend.misconception_engine import SymbolicMisconceptionEngine
from backend.question_bank import QUESTION_BANK

app = FastAPI(
    title="CogniMath Adaptive Diagnostic Engine",
    description="Bayesian Knowledge Tracing & SymPy Symbolic Misconception Engine",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://bismac707.github.io", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session state (cleanly extendable to SQL/PostgreSQL)
tracer = BayesianKnowledgeTracer()
diagnoser = SymbolicMisconceptionEngine()
attempt_history: List[Dict] = []
used_question_ids: List[str] = []


class SubmissionPayload(BaseModel):
    question_id: str
    student_answer: str


@app.get("/")
def serve_frontend():
    frontend_path = Path(__file__).resolve().parent.parent / "frontend" / "index.html"
    return FileResponse(frontend_path)


@app.get("/api/next-question")
def get_next_question():
    target_skill = tracer.recommend_next_skill()
    candidates = [q for q in QUESTION_BANK if q["skill_id"] == target_skill]

    # Prefer unseen questions within the target skill first
    unseen = [q for q in candidates if q["id"] not in used_question_ids]
    pool = unseen if unseen else candidates
    selected = random.choice(pool)

    if selected["id"] not in used_question_ids:
        used_question_ids.append(selected["id"])

    return {
        "question": {
            "id": selected["id"],
            "skill_id": selected["skill_id"],
            "difficulty": selected["difficulty"],
            "prompt_latex": selected["prompt_latex"],
        },
        "mastery_states": tracer.get_all_states(),
    }


@app.post("/api/submit")
def submit_answer(payload: SubmissionPayload):
    question = next((q for q in QUESTION_BANK if q["id"] == payload.question_id), None)
    if not question:
        raise HTTPException(status_code=404, detail="Question ID not found.")

    diagnosis = diagnoser.evaluate(
        student_input=payload.student_answer,
        expected_expr_str=question["expected_expr"],
        misconception_signatures=question["signatures"],
    )

    # Update Bayesian Mastery only if syntax was valid
    if diagnosis.misconception_code != "SYNTAX_INVALID":
        updated_skill = tracer.update_mastery(question["skill_id"], diagnosis.is_correct)
    else:
        updated_skill = tracer.skills[question["skill_id"]]

    record = {
        "step": len(attempt_history) + 1,
        "question_id": question["id"],
        "skill_id": question["skill_id"],
        "student_answer": payload.student_answer,
        "is_correct": diagnosis.is_correct,
        "misconception_code": diagnosis.misconception_code,
        "misconception_title": diagnosis.misconception_title,
        "updated_mastery": round(updated_skill.p_mastery, 4),
    }
    attempt_history.append(record)

    return {
        "diagnosis": {
            "is_correct": diagnosis.is_correct,
            "normalized_expr": diagnosis.normalized_student_expr,
            "code": diagnosis.misconception_code,
            "title": diagnosis.misconception_title,
            "feedback": diagnosis.diagnostic_feedback,
            "hint": diagnosis.remediation_hint,
        },
        "updated_skill": updated_skill.to_dict(),
        "mastery_states": tracer.get_all_states(),
        "history": attempt_history,
    }


@app.post("/api/reset")
def reset_session():
    global tracer, attempt_history, used_question_ids
    tracer = BayesianKnowledgeTracer()
    attempt_history = []
    used_question_ids = []
    return {"status": "reset", "mastery_states": tracer.get_all_states()}


@app.get("/api/cohort-analytics")
def get_cohort_analytics():
    """
    Provides realistic synthetic classroom telemetry (N=42 students)
    for the Teacher Analytics view so reviewers can explore aggregate diagnostics immediately.
    """
    return {
        "cohort_size": 42,
        "avg_mastery_rate": 0.74,
        "top_misconceptions": [
            {"code": "FRESHMAN_DREAM", "label": "(a+b)² ≠ a²+b² (Missing 2ab)", "count": 19, "skill": "Quadratics"},
            {"code": "CHAIN_RULE_OMITTED", "label": "Omitted Inner Derivative g'(x)", "count": 16, "skill": "Calculus"},
            {"code": "NEG_DIST_SIGN", "label": "Double-Negative Distribution", "count": 14, "skill": "Linear Algebra"},
            {"code": "DIST_PARTIAL", "label": "Incomplete Constant Distribution", "count": 11, "skill": "Linear Algebra"},
            {"code": "CONST_DERIV_NONZERO", "label": "Non-Zero Constant Derivative", "count": 7, "skill": "Calculus"},
        ],
        "skill_distribution": {
            "Linear Expansion": {"mastered": 34, "developing": 6, "at_risk": 2},
            "Quadratic Identities": {"mastered": 25, "developing": 11, "at_risk": 6},
            "Power & Chain Rule": {"mastered": 21, "developing": 13, "at_risk": 8},
        },
    }