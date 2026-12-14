"""Live transactional user feedback + in-DB ai.analyze_sentiment() for HTAP personalization."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.db import query_all, query_one
from app.models import FeedbackRequest

router = APIRouter(prefix="/api/v1/feedback", tags=["Live Feedback (OLTP + Sentiment AI)"])


@router.post(
    "",
    summary="Record live user feedback and score comment sentiment inside SQL with ai.analyze_sentiment()",
)
async def submit_feedback(req: FeedbackRequest) -> dict:
    item, _ = query_one("SELECT item_id, title, domain FROM catalog_items WHERE item_id = %s", (req.item_id,))
    if not item:
        raise HTTPException(status_code=404, detail=f"Catalog item '{req.item_id}' not found.")

    sentiment = None
    sentiment_ms = 0.0
    if req.comment and req.comment.strip():
        try:
            row, sentiment_ms = query_one(
                "SELECT ai.analyze_sentiment(input => %s) AS sentiment",
                (req.comment.strip(),),
            )
            sentiment = row["sentiment"] if row else None
        except Exception:
            sentiment = None

    inserted, ins_ms = query_one(
        """
        INSERT INTO user_feedback (user_id, request_id, item_id, event_type, rating, comment, ai_sentiment)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING feedback_id, user_id, item_id, event_type, rating, ai_sentiment, created_at
        """,
        (req.user_id or "demo-user", req.request_id, req.item_id, req.event_type, req.rating, req.comment, sentiment),
    )
    return {
        "status": "recorded",
        "item_title": item["title"],
        "feedback": inserted,
        "ai_sentiment_ms": sentiment_ms,
        "insert_ms": ins_ms,
        "note": "Live OLTP feedback is joined with historical Iceberg engagement on every future recommendation call.",
    }


@router.get("/recent", summary="List recent live user feedback with AI sentiment tags")
async def recent_feedback(limit: int = 20) -> dict:
    rows, elapsed = query_all(
        """
        SELECT f.feedback_id, f.user_id, f.item_id, c.title, c.domain,
               f.event_type, f.rating, f.comment, f.ai_sentiment, f.created_at
        FROM user_feedback f
        JOIN catalog_items c ON c.item_id = f.item_id
        ORDER BY f.created_at DESC
        LIMIT %s
        """,
        (min(max(limit, 1), 100),),
    )
    return {"elapsed_ms": elapsed, "count": len(rows), "feedback": rows}
