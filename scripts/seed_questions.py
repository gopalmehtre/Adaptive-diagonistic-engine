"""
Seed script – inserts 20 GRE-style questions into MongoDB.
Run once:  python scripts/seed_questions.py
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "adaptive_engine")

QUESTIONS = [
    # ── Algebra (difficulties: 0.1 – 0.5) ──────────────────────────────────
    {
        "text": "If 3x + 7 = 22, what is the value of x?",
        "options": ["A) 3", "B) 4", "C) 5", "D) 6"],
        "correct_answer": "C",
        "difficulty": 0.15,
        "discrimination": 1.0,
        "topic": "Algebra",
        "tags": ["linear equations", "easy"],
    },
    {
        "text": "Solve for y: 2y − 4 = 10",
        "options": ["A) 5", "B) 6", "C) 7", "D) 8"],
        "correct_answer": "C",
        "difficulty": 0.20,
        "discrimination": 1.0,
        "topic": "Algebra",
        "tags": ["linear equations", "easy"],
    },
    {
        "text": "What is the solution set of |x − 3| = 5?",
        "options": ["A) {−2, 8}", "B) {2, 8}", "C) {−8, 2}", "D) {−2, −8}"],
        "correct_answer": "A",
        "difficulty": 0.40,
        "discrimination": 1.2,
        "topic": "Algebra",
        "tags": ["absolute value", "medium"],
    },
    {
        "text": "If f(x) = x² − 4x + 4, for what value of x does f(x) = 0?",
        "options": ["A) 0", "B) 2", "C) −2", "D) 4"],
        "correct_answer": "B",
        "difficulty": 0.45,
        "discrimination": 1.0,
        "topic": "Algebra",
        "tags": ["quadratic", "medium"],
    },
    {
        "text": "The roots of x² − 5x + 6 = 0 are:",
        "options": ["A) 1 and 6", "B) 2 and 3", "C) −2 and −3", "D) −1 and 6"],
        "correct_answer": "B",
        "difficulty": 0.50,
        "discrimination": 1.1,
        "topic": "Algebra",
        "tags": ["quadratic", "medium"],
    },
    # ── Arithmetic / Number Theory ───────────────────────────────────────────
    {
        "text": "What is the remainder when 157 is divided by 12?",
        "options": ["A) 1", "B) 3", "C) 5", "D) 7"],
        "correct_answer": "A",
        "difficulty": 0.30,
        "discrimination": 1.0,
        "topic": "Arithmetic",
        "tags": ["remainders", "easy"],
    },
    {
        "text": "The LCM of 8, 12, and 18 is:",
        "options": ["A) 36", "B) 72", "C) 144", "D) 216"],
        "correct_answer": "B",
        "difficulty": 0.35,
        "discrimination": 1.0,
        "topic": "Arithmetic",
        "tags": ["LCM", "medium"],
    },
    {
        "text": "If a prime number p satisfies p² < 50, which of the following could be p?",
        "options": ["A) 7", "B) 8", "C) 9", "D) 11"],
        "correct_answer": "A",
        "difficulty": 0.45,
        "discrimination": 1.0,
        "topic": "Arithmetic",
        "tags": ["primes", "medium"],
    },
    # ── Geometry ────────────────────────────────────────────────────────────
    {
        "text": "A circle has a circumference of 10π. What is its area?",
        "options": ["A) 25π", "B) 50π", "C) 100π", "D) 10π"],
        "correct_answer": "A",
        "difficulty": 0.50,
        "discrimination": 1.1,
        "topic": "Geometry",
        "tags": ["circles", "medium"],
    },
    {
        "text": "In a right triangle, the legs are 6 and 8. What is the hypotenuse?",
        "options": ["A) 9", "B) 10", "C) 12", "D) 14"],
        "correct_answer": "B",
        "difficulty": 0.25,
        "discrimination": 1.0,
        "topic": "Geometry",
        "tags": ["Pythagorean theorem", "easy"],
    },
    {
        "text": "Two parallel lines are cut by a transversal. If one interior angle is 65°, the co-interior (same-side interior) angle is:",
        "options": ["A) 65°", "B) 115°", "C) 25°", "D) 90°"],
        "correct_answer": "B",
        "difficulty": 0.40,
        "discrimination": 1.0,
        "topic": "Geometry",
        "tags": ["parallel lines", "medium"],
    },
    # ── Vocabulary ──────────────────────────────────────────────────────────
    {
        "text": "Choose the word most similar in meaning to LOQUACIOUS:",
        "options": ["A) taciturn", "B) garrulous", "C) reticent", "D) laconic"],
        "correct_answer": "B",
        "difficulty": 0.55,
        "discrimination": 1.2,
        "topic": "Vocabulary",
        "tags": ["synonyms", "medium"],
    },
    {
        "text": "EPHEMERAL most nearly means:",
        "options": ["A) permanent", "B) transient", "C) substantial", "D) ancient"],
        "correct_answer": "B",
        "difficulty": 0.45,
        "discrimination": 1.0,
        "topic": "Vocabulary",
        "tags": ["synonyms", "medium"],
    },
    {
        "text": "The word OBFUSCATE means to:",
        "options": ["A) clarify", "B) celebrate", "C) confuse", "D) simplify"],
        "correct_answer": "C",
        "difficulty": 0.65,
        "discrimination": 1.3,
        "topic": "Vocabulary",
        "tags": ["definitions", "hard"],
    },
    {
        "text": "ENERVATE is closest in meaning to:",
        "options": ["A) energise", "B) weaken", "C) anger", "D) encourage"],
        "correct_answer": "B",
        "difficulty": 0.70,
        "discrimination": 1.2,
        "topic": "Vocabulary",
        "tags": ["synonyms", "hard"],
    },
    # ── Data Interpretation / Statistics ────────────────────────────────────
    {
        "text": "The mean of five numbers is 12. If four of the numbers are 8, 10, 14, and 16, what is the fifth number?",
        "options": ["A) 10", "B) 11", "C) 12", "D) 14"],
        "correct_answer": "C",
        "difficulty": 0.35,
        "discrimination": 1.0,
        "topic": "Statistics",
        "tags": ["mean", "easy"],
    },
    {
        "text": "The median of {3, 7, 7, 9, 12, 14, 21} is:",
        "options": ["A) 7", "B) 9", "C) 10", "D) 12"],
        "correct_answer": "B",
        "difficulty": 0.30,
        "discrimination": 1.0,
        "topic": "Statistics",
        "tags": ["median", "easy"],
    },
    # ── Advanced Algebra / Functions (hard) ─────────────────────────────────
    {
        "text": "If g(x) = 2x² + 3x − 5, what is g(−2)?",
        "options": ["A) −3", "B) 0", "C) −7", "D) 1"],
        "correct_answer": "A",
        "difficulty": 0.75,
        "discrimination": 1.3,
        "topic": "Algebra",
        "tags": ["functions", "hard"],
    },
    {
        "text": "For what values of k does kx² + 4x + k = 0 have two real roots?",
        "options": ["A) k > 2", "B) 0 < k < 2", "C) -2 < k < 0 or 0 < k < 2", "D) k = 2"],
        "correct_answer": "C",
        "difficulty": 0.90,
        "discrimination": 1.4,
        "topic": "Algebra",
        "tags": ["discriminant", "very hard"],
    },
    {
        "text": "How many distinct 4-letter arrangements can be formed from the letters of the word 'MATH'?",
        "options": ["A) 12", "B) 16", "C) 24", "D) 48"],
        "correct_answer": "C",
        "difficulty": 0.60,
        "discrimination": 1.1,
        "topic": "Combinatorics",
        "tags": ["permutations", "medium"],
    },
]


async def seed():
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client[DATABASE_NAME]

    # Clear existing questions
    await db["questions"].delete_many({})
    result = await db["questions"].insert_many(QUESTIONS)
    print(f"✅ Inserted {len(result.inserted_ids)} questions into '{DATABASE_NAME}.questions'")

    # Create index on difficulty for fast adaptive queries
    await db["questions"].create_index("difficulty")
    await db["sessions"].create_index("student_id")
    print("✅ Indexes created.")

    client.close()


if __name__ == "__main__":
    asyncio.run(seed())
