# AI-Driven Adaptive Diagnostic Engine

A 1-Dimension adaptive testing prototype for GRE-style questions, built with **FastAPI**, **MongoDB**, and the **Anthropic API**. The engine uses **Item Response Theory (IRT)** to dynamically select questions matched to each student's current ability estimate, and generates a personalised AI study plan at the end of the test.

---

## Project Structure

```
adaptive-diagnostic-engine/
├── app/
│   ├── main.py               # FastAPI entry point
│   ├── config.py             # Settings (loaded from .env)
│   ├── database.py           # Motor async MongoDB client
│   ├── models/
│   │   ├── question.py       # Question + QuestionOut schemas
│   │   └── session.py        # UserSession, AnswerRecord, summaries
│   ├── routes/
│   │   └── engine.py         # API route handlers
│   └── services/
│       ├── irt.py            # IRT algorithm (1PL / 2PL)
│       ├── question_service.py
│       ├── session_service.py
│       └── ai_service.py     # Anthropic study plan generation
├── scripts/
│   ├── seed_questions.py     # Seeds 20 GRE questions into MongoDB
│   └── demo_session.py       # Interactive CLI demo
├── requirements.txt
├── .env.example
└── README.md
```

---

## Quick Start

### 1. Prerequisites

- Python 3.10+
- MongoDB (local or Atlas)
- Anthropic API key

### 2. Clone & install

```bash
git clone https://github.com/your-username/adaptive-diagnostic-engine.git
cd adaptive-diagnostic-engine
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env and fill in:
#   MONGODB_URI=mongodb://localhost:27017
#   DATABASE_NAME=adaptive_engine
#   ANTHROPIC_API_KEY=sk-ant-...
```

### 4. Seed the database

```bash
python scripts/seed_questions.py
```

### 5. Run the API server

```bash
uvicorn app.main:app --reload
```

Visit **http://127.0.0.1:8000/docs** for the interactive Swagger UI.

### 6. (Optional) Run the interactive CLI demo

```bash
python scripts/demo_session.py
```

---

## API Documentation

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/api/session` | Start a new test session |
| `GET` | `/api/next-question?session_id=…` | Fetch the next adaptive question |
| `POST` | `/api/submit-answer` | Submit an answer, get live summary |
| `GET` | `/api/session/{session_id}` | Get current / final session state |

### POST `/api/session`
```json
Request:  { "student_id": "alice_42" }
Response: { "session_id": "…", "student_id": "alice_42", "ability": 0.0 }
```

### GET `/api/next-question?session_id=…`
```json
Response: {
  "id": "…",
  "text": "If 3x + 7 = 22, what is x?",
  "options": ["A) 3", "B) 4", "C) 5", "D) 6"],
  "difficulty": 0.15,
  "topic": "Algebra",
  "tags": ["linear equations"]
}
```
> ⚠️ `correct_answer` is **never** sent to the client.

### POST `/api/submit-answer`
```json
Request:  { "session_id": "…", "question_id": "…", "answer": "C" }
Response: {
  "session_id": "…",
  "student_id": "alice_42",
  "ability": 0.312,
  "total_questions": 3,
  "correct": 2,
  "accuracy": 0.67,
  "topics_missed": ["Vocabulary"],
  "is_complete": false,
  "study_plan": null
}
```
When `is_complete` is `true` a `study_plan` string is included.

---

## Adaptive Algorithm Explained

### IRT Foundation (1PL / 2PL Logistic Model)

The probability of a correct response is given by the **2-Parameter Logistic model**:

```
P(θ, b, a) = 1 / (1 + exp(−a · (θ − b)))
```

| Symbol | Meaning |
|--------|---------|
| `θ` (theta) | Student's latent ability on a standard normal scale (−4 to +4) |
| `b` | Item difficulty on the same scale |
| `a` | Item discrimination (default 1.0 → reduces to 1PL) |

The assignment stores difficulty in [0.1, 1.0]. We map it to the IRT scale linearly:

```
b = (difficulty − 0.1) / 0.9 × 4 − 2    →   0.1 → −2,  0.55 → 0,  1.0 → +2
```

### Ability Update (Newton-Raphson MLE)

After each response, theta is updated using the standard MLE scoring step:

```
Δθ = Σ(u_i − P_i) / Σ(P_i · (1 − P_i))
θ_new = θ_old + lr · Δθ
```

- `u_i` = 1 if correct, 0 if incorrect  
- `P_i` = predicted probability at current `θ`  
- `lr` = learning rate (0.5) to keep early estimates stable  

### Question Selection (Maximum Information)

The item with `b ≈ θ` carries maximum Fisher Information. Each round we target:

```
target_difficulty = (θ + 2) / 4 × 0.9 + 0.1
```

MongoDB then returns the un-asked question whose `difficulty` is closest to this target.

---

## AI Integration

Once the 10-question session is complete, the student's performance data (accuracy, IRT theta, missed topics) is sent to `claude-sonnet-4-20250514` via the Anthropic API. The model returns a **3-step personalised study plan** tailored to the specific weaknesses identified.

Prompt design principles used:
- Structured performance summary in the prompt
- Explicit output format instruction (numbered 3 steps)
- Role-priming ("You are an expert GRE tutor")

---

## MongoDB Schema

### `questions` collection
```json
{
  "_id": ObjectId,
  "text": "string",
  "options": ["A) …", "B) …", "C) …", "D) …"],
  "correct_answer": "A",
  "difficulty": 0.55,
  "discrimination": 1.0,
  "topic": "Algebra",
  "tags": ["quadratic", "medium"]
}
```
Index: `difficulty` (for fast adaptive selection)

### `sessions` collection
```json
{
  "_id": ObjectId,
  "student_id": "string",
  "ability": 0.312,
  "questions_asked": ["id1", "id2", "…"],
  "answers": [
    {
      "question_id": "…",
      "topic": "Algebra",
      "difficulty": 0.45,
      "user_answer": "B",
      "correct_answer": "B",
      "is_correct": true,
      "ability_after": 0.312
    }
  ],
  "is_complete": false,
  "study_plan": null,
  "created_at": "ISO datetime",
  "updated_at": "ISO datetime"
}
```
Index: `student_id`

---

## AI Log — How AI Tools Were Used

**What AI accelerated:**
- Boilerplate scaffolding (FastAPI lifespan, Motor async setup)
- Generating all 20 GRE-style questions with calibrated difficulty metadata
- Drafting the Newton-Raphson IRT update formula and its Python implementation
- Writing Pydantic v2 model configs and alias handling

**Challenges AI could not fully solve:**
- Fine-tuning the `learning_rate` for the IRT update — required manual experimentation to prevent theta from oscillating wildly on short (10-question) sessions
- Deciding on the right difficulty→theta linear mapping range; needed domain knowledge about IRT scale conventions
- Debugging Motor's async ObjectId serialisation in aggregation pipelines — required reading Motor docs directly

---

## Evaluation Checklist

| Criterion | How addressed |
|-----------|---------------|
| System Design | Separate `questions` and `sessions` collections; compound MongoDB aggregation for item selection; async Motor client |
| Algorithmic Logic | Mathematically grounded 1PL/2PL IRT with Newton-Raphson MLE update |
| AI Proficiency | Structured prompt with performance data → 3-step study plan via Anthropic API |
| Code Hygiene | `.env` for secrets, full type hints, Pydantic validation, HTTP error codes, separation of concerns across services |
