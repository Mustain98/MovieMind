from typing import Optional

from sqlmodel import Session
from transformers import pipeline

from app.models import MovieEvent, Sentiment


_sentiment_pipeline = None


LABEL_MAP = {
    "LABEL_0": Sentiment.Negative,
    "LABEL_1": Sentiment.Neutral,
    "LABEL_2": Sentiment.Positive,
    "negative": Sentiment.Negative,
    "neutral": Sentiment.Neutral,
    "positive": Sentiment.Positive,
}


def get_sentiment_pipeline():
    global _sentiment_pipeline

    if _sentiment_pipeline is None:
        _sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model="cardiffnlp/twitter-roberta-base-sentiment-latest",
        )

    return _sentiment_pipeline


def analyze_sentiment(text: str) -> Sentiment:
    if not text or not text.strip():
        return Sentiment.Neutral

    result = get_sentiment_pipeline()(text[:512])[0]
    label = result["label"]

    return LABEL_MAP.get(label, Sentiment.Neutral)


def get_rating_sentiment(rating: float) -> Sentiment:
    if rating >= 4:
        return Sentiment.Positive

    if rating == 3:
        return Sentiment.Neutral

    return Sentiment.Negative


def create_movie_event(
    session: Session,
    movie_id: str,
    user_id: Optional[str],
    event_type: str,
    value: Optional[float] = None,
    sentiment: Optional[Sentiment] = None,
) -> MovieEvent:
    event = MovieEvent(
        user_id=user_id,
        movie_id=movie_id,
        event_type=event_type,
        value=value,
        sentiment=sentiment,
    )

    session.add(event)
    return event


def log_movie_view_event(
    session: Session,
    movie_id: str,
    user_id: Optional[str] = None,
) -> MovieEvent:
    return create_movie_event(
        session=session,
        movie_id=movie_id,
        user_id=user_id,
        event_type="view",
        sentiment=Sentiment.Neutral,
    )


def log_rating_event(
    session: Session,
    movie_id: str,
    user_id: str,
    rating: float,
) -> MovieEvent:
    sentiment = get_rating_sentiment(rating)

    return create_movie_event(
        session=session,
        movie_id=movie_id,
        user_id=user_id,
        event_type="rating",
        value=rating,
        sentiment=sentiment,
    )


def log_watchlist_add_event(
    session: Session,
    movie_id: str,
    user_id: str,
) -> MovieEvent:
    return create_movie_event(
        session=session,
        movie_id=movie_id,
        user_id=user_id,
        event_type="watchlist_add",
        sentiment=Sentiment.Positive,
    )


def log_comment_event(
    session: Session,
    movie_id: str,
    user_id: str,
    comment_text: str,
) -> MovieEvent:
    sentiment = analyze_sentiment(comment_text)

    return create_movie_event(
        session=session,
        movie_id=movie_id,
        user_id=user_id,
        event_type="comment",
        sentiment=sentiment,
    )