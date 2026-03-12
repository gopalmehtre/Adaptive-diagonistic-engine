from datetime import datetime
from typing import Optional
from bson import ObjectId
from bson.errors import InvalidId

from app.database import get_db
from app.models.session import UserSession, AnswerRecord, SessionSummary
from app.models.question import QuestionOut
from app.services.irt import update_ability, select_next_difficulty
from app.services.question_service import get_next_question, get_question_by_id
from app.services.ai_service import generate_study_plan

MAX_QUESTIONS = 10


async def create_session(student_id: str) -> UserSession:
    db = get_db()
    session = UserSession(student_id=student_id)
    doc = session.model_dump(by_alias=False)
    doc.pop("id", None)
    result = await db["sessions"].insert_one(doc)
    session.id = str(result.inserted_id)
    return session


async def get_session(session_id: str) -> Optional[UserSession]:
    db = get_db()
    try:
        oid = ObjectId(session_id)
    except (InvalidId, TypeError):
        return None

    doc = await db["sessions"].find_one({"_id": oid})
    if not doc:
        return None
    doc["_id"] = str(doc["_id"])
    return UserSession(**doc)


async def fetch_next_question(session_id: str) -> Optional[QuestionOut]:
    session = await get_session(session_id)
    if not session or session.is_complete:
        return None

    target_difficulty = select_next_difficulty(session.ability)
    return await get_next_question(target_difficulty, session.questions_asked)


async def process_answer(
    session_id: str,
    question_id: str,
    user_answer: str,
) -> SessionSummary:
    try:
        session_oid = ObjectId(session_id)
    except (InvalidId, TypeError):
        raise ValueError("Invalid session id")

    session = await get_session(session_id)
    if not session:
        raise ValueError("Session not found")
    if session.is_complete:
        raise ValueError("Session already complete")

    if question_id in session.questions_asked:
        raise ValueError("Question already answered")

    expected_question = await fetch_next_question(session_id)
    if not expected_question:
        raise ValueError("No next question available")
    if question_id != expected_question.id:
        raise ValueError("Submitted question does not match the current adaptive question")

    question = await get_question_by_id(question_id)
    if not question:
        raise ValueError("Question not found")

    is_correct = user_answer.strip().upper() == question.correct_answer.strip().upper()

    # Temporarily append new answer to compute updated theta
    new_answers = list(session.answers) + [
        AnswerRecord(
            question_id=question_id,
            topic=question.topic,
            difficulty=question.difficulty,
            user_answer=user_answer,
            correct_answer=question.correct_answer,
            is_correct=is_correct,
            ability_after=0.0,   # placeholder, filled below
        )
    ]

    new_theta = update_ability(session.ability, new_answers)
    new_answers[-1].ability_after = new_theta

    asked = session.questions_asked + [question_id]
    is_complete = len(asked) >= MAX_QUESTIONS
    study_plan = session.study_plan

    db = get_db()
    await db["sessions"].update_one(
        {"_id": session_oid},
        {
            "$set": {
                "ability": new_theta,
                "questions_asked": asked,
                "answers": [a.model_dump() for a in new_answers],
                "is_complete": is_complete,
                "study_plan": study_plan,
                "updated_at": datetime.utcnow(),
            }
        },
    )

    # Generate the study plan only after persisting the final answer.
    if is_complete and not study_plan:
        topics_missed = [r.topic for r in new_answers if not r.is_correct]
        correct_count = sum(1 for r in new_answers if r.is_correct)
        try:
            study_plan = await generate_study_plan(
                topics_missed=topics_missed,
                ability=new_theta,
                total_questions=len(new_answers),
                correct=correct_count,
            )
        except Exception:
            study_plan = "Study plan could not be generated at this time."

        await db["sessions"].update_one(
            {"_id": session_oid},
            {"$set": {"study_plan": study_plan, "updated_at": datetime.utcnow()}},
        )

    correct_count = sum(1 for r in new_answers if r.is_correct)
    return SessionSummary(
        session_id=session_id,
        student_id=session.student_id,
        ability=new_theta,
        total_questions=len(new_answers),
        correct=correct_count,
        accuracy=round(correct_count / len(new_answers), 2),
        topics_missed=[r.topic for r in new_answers if not r.is_correct],
        is_complete=is_complete,
        study_plan=study_plan,
    )
