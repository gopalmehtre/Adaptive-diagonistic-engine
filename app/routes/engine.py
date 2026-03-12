from fastapi import APIRouter, HTTPException
from app.models.session import (
    StartSessionRequest,
    SubmitAnswerRequest,
    SessionSummary,
    UserSession,
)
from app.models.question import QuestionOut
from app.services.session_service import (
    create_session,
    fetch_next_question,
    process_answer,
    get_session,
)

router = APIRouter(prefix="/api", tags=["Adaptive Engine"])


# ── POST /api/session ─────────────────────────────────────────────────────────
@router.post("/session", response_model=dict, summary="Start a new test session")
async def start_session(body: StartSessionRequest):
    """
    Create a new UserSession for the given student.
    Returns the session_id to use in subsequent calls.
    """
    session = await create_session(body.student_id)
    return {"session_id": session.id, "student_id": session.student_id, "ability": session.ability}


# ── GET /api/next-question ────────────────────────────────────────────────────
@router.get("/next-question", response_model=QuestionOut, summary="Fetch next adaptive question")
async def next_question(session_id: str):
    """
    Returns the next question calibrated to the student's current ability estimate.
    The correct answer is **never** included in the response.
    """
    question = await fetch_next_question(session_id)
    if not question:
        raise HTTPException(status_code=404, detail="No more questions available or session complete.")
    return question


# ── POST /api/submit-answer ───────────────────────────────────────────────────
@router.post("/submit-answer", response_model=SessionSummary, summary="Submit an answer")
async def submit_answer(body: SubmitAnswerRequest):
    """
    Record the student's answer, update the IRT ability estimate, and return
    a live session summary.  When the 10th answer is submitted the session is
    marked complete and an AI-generated study plan is included.
    """
    try:
        summary = await process_answer(body.session_id, body.question_id, body.answer)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return summary


# ── GET /api/session/{session_id} ─────────────────────────────────────────────
@router.get("/session/{session_id}", response_model=SessionSummary, summary="Get session summary")
async def session_summary(session_id: str):
    """Retrieve the current state / final results of a session."""
    session = await get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    correct = sum(1 for a in session.answers if a.is_correct)
    total = len(session.answers)

    return SessionSummary(
        session_id=session_id,
        student_id=session.student_id,
        ability=session.ability,
        total_questions=total,
        correct=correct,
        accuracy=round(correct / total, 2) if total else 0.0,
        topics_missed=[a.topic for a in session.answers if not a.is_correct],
        is_complete=session.is_complete,
        study_plan=session.study_plan,
    )
