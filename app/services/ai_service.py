"""
AI service – uses the Anthropic API to generate a personalised 3-step study plan
based on the student's performance data.
"""

from typing import List
import anthropic
from starlette.concurrency import run_in_threadpool
from app.config import settings


def _ability_to_level(theta: float) -> str:
    if theta < -1.0:
        return "beginner"
    if theta < 0.5:
        return "intermediate"
    return "advanced"


async def generate_study_plan(
    topics_missed: List[str],
    ability: float,
    total_questions: int,
    correct: int,
) -> str:
    if not settings.ANTHROPIC_API_KEY:
        return "No API key configured – study plan unavailable."

    level = _ability_to_level(ability)
    accuracy = round(correct / total_questions * 100) if total_questions else 0
    missed_summary = ", ".join(topics_missed) if topics_missed else "none"

    prompt = f"""You are an expert GRE tutor. A student just completed an adaptive diagnostic test.

Performance summary:
- Questions answered: {total_questions}
- Correct answers: {correct} ({accuracy}%)
- Estimated proficiency level: {level} (IRT theta = {ability:.2f})
- Topics with incorrect answers: {missed_summary}

Generate a concise, actionable **3-step personalised study plan** for this student.
Each step should:
1. Target a specific weakness or skill gap from the data above.
2. Include a concrete study activity (e.g., resource type, practice method).
3. Suggest a realistic time allocation.

Format the plan as three numbered steps. Be encouraging but honest."""

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    message = await run_in_threadpool(
        client.messages.create,
        model="claude-sonnet-4-20250514",
        max_tokens=600,
        messages=[{"role": "user", "content": prompt}],
    )

    if not message.content:
        return "Study plan could not be generated at this time."

    first_block = message.content[0]
    return getattr(first_block, "text", "Study plan could not be generated at this time.")
