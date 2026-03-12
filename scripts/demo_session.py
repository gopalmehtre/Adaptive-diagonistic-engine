"""
Interactive demo – runs a full adaptive test session via the API.
Requires the FastAPI server to be running: uvicorn app.main:app --reload

Usage:  python scripts/demo_session.py
"""

import httpx
import asyncio

BASE = "http://127.0.0.1:8000/api"
MAX_Q = 10


async def run_demo():
    async with httpx.AsyncClient(timeout=60) as client:
        summary = None
        # 1. Start session
        r = await client.post(f"{BASE}/session", json={"student_id": "demo_student_001"})
        r.raise_for_status()
        session_id = r.json()["session_id"]
        print(f"\n🎯 Session started | ID: {session_id}\n{'─'*60}")

        for q_num in range(1, MAX_Q + 1):
            # 2. Get next question
            r = await client.get(f"{BASE}/next-question", params={"session_id": session_id})
            if r.status_code == 404:
                print("No more questions available.")
                break

            q = r.json()
            print(f"\nQuestion {q_num}  [Topic: {q['topic']} | Difficulty: {q['difficulty']:.2f}]")
            print(f"  {q['text']}")
            for opt in q["options"]:
                print(f"    {opt}")

            answer = input("  Your answer (A/B/C/D): ").strip().upper()

            # 3. Submit answer
            r = await client.post(
                f"{BASE}/submit-answer",
                json={"session_id": session_id, "question_id": q["id"], "answer": answer},
            )
            r.raise_for_status()
            summary = r.json()

            correct_count = summary["correct"]
            total = summary["total_questions"]
            theta = summary["ability"]
            print(f"  ✔ {correct_count}/{total} correct | Ability estimate θ = {theta:.3f}")

            if summary["is_complete"]:
                break

        # 4. Print final results
        print(f"\n{'═'*60}")
        print("TEST COMPLETE")
        if summary is None:
            print("  No answers were submitted.")
            print("═"*60)
            return

        print(f"  Final ability (θ): {summary['ability']:.3f}")
        print(f"  Accuracy: {summary['accuracy']*100:.0f}%")
        if summary.get("study_plan"):
            print("\n📚 AI-Generated Personalised Study Plan:")
            print(summary["study_plan"])
        print("═"*60)


if __name__ == "__main__":
    asyncio.run(run_demo())
