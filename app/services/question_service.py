from typing import Optional, List
from app.database import get_db
from app.models.question import QuestionModel, QuestionOut
from bson import ObjectId
from bson.errors import InvalidId


async def get_next_question(
    target_difficulty: float,
    exclude_ids: List[str],
) -> Optional[QuestionOut]:
    """
    Fetch the question whose difficulty is closest to target_difficulty,
    excluding already-asked questions.
    """
    db = get_db()
    exclude_object_ids = []
    for id_ in exclude_ids:
        if not id_:
            continue
        try:
            exclude_object_ids.append(ObjectId(id_))
        except (InvalidId, TypeError):
            # Ignore malformed ids instead of failing the whole query.
            continue

    # MongoDB aggregation: compute abs(difficulty - target) and sort
    pipeline = [
        {"$match": {"_id": {"$nin": exclude_object_ids}}},
        {"$addFields": {"diff_dist": {"$abs": {"$subtract": ["$difficulty", target_difficulty]}}}},
        {"$sort": {"diff_dist": 1}},
        {"$limit": 1},
    ]

    cursor = db["questions"].aggregate(pipeline)
    docs = await cursor.to_list(length=1)

    if not docs:
        return None

    doc = docs[0]
    return QuestionOut(
        id=str(doc["_id"]),
        text=doc["text"],
        options=doc["options"],
        difficulty=doc["difficulty"],
        topic=doc["topic"],
        tags=doc.get("tags", []),
    )


async def get_question_by_id(question_id: str) -> Optional[QuestionModel]:
    db = get_db()
    try:
        oid = ObjectId(question_id)
    except (InvalidId, TypeError):
        return None

    doc = await db["questions"].find_one({"_id": oid})
    if not doc:
        return None
    doc["_id"] = str(doc["_id"])
    return QuestionModel(**doc)
