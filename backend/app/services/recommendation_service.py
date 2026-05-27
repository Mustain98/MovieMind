from datetime import datetime, timezone, timedelta

from sqlmodel import Session, select

from app.models import Movie, MovieEvent, Sentiment
from app.services.embedding_service import (
    get_movie_vectors,
    search_movies_by_vector,
)


def get_event_weight(event: MovieEvent) -> float:
    """
    Higher weight = stronger recommendation signal.

    Your chosen logic:
    - View is strong
    - Watchlist is weak
    - Rating is strongest
    - Comment depends on sentiment
    """

    if event.event_type == "rating":
        if event.sentiment == Sentiment.Positive:
            return 1.0
        if event.sentiment == Sentiment.Neutral:
            return 0.2
        if event.sentiment == Sentiment.Negative:
            return -0.8

    if event.event_type == "view":
        return 0.8

    if event.event_type == "watchlist_add":
        return 0.4

    if event.event_type == "comment":
        if event.sentiment == Sentiment.Positive:
            return 0.7
        if event.sentiment == Sentiment.Neutral:
            return 0.2
        if event.sentiment == Sentiment.Negative:
            return -0.6

    return 0.0


def get_recent_user_events(
    session: Session,
    user_id: str,
    days: int = 7,
) -> list[MovieEvent]:
    since = datetime.now(timezone.utc) - timedelta(days=days)

    statement = (
        select(MovieEvent)
        .where(MovieEvent.user_id == user_id)
        .where(MovieEvent.created_at >= since)
        .order_by(MovieEvent.created_at.desc())
    )

    return session.exec(statement).all()


def build_user_profile_vector(
    events: list[MovieEvent],
) -> tuple[list[float] | None, set[str]]:
    interacted_movie_ids = {event.movie_id for event in events}

    useful_events: list[tuple[MovieEvent, float]] = []

    for event in events:
        weight = get_event_weight(event)

        # For MVP, only use positive signals to build the profile.
        # Negative events are still excluded from recommendation result.
        if weight > 0:
            useful_events.append((event, weight))

    if not useful_events:
        return None, interacted_movie_ids

    movie_ids = list({event.movie_id for event, _ in useful_events})

    vector_map = get_movie_vectors(movie_ids)

    weighted_vectors = []
    weights = []

    for event, weight in useful_events:
        vector = vector_map.get(event.movie_id)

        if vector is None:
            continue

        weighted_vector = [value * weight for value in vector]

        weighted_vectors.append(weighted_vector)
        weights.append(weight)

    if not weighted_vectors:
        return None, interacted_movie_ids

    total_weight = sum(weights)

    if total_weight == 0:
        return None, interacted_movie_ids

    vector_size = len(weighted_vectors[0])

    user_vector = []

    for i in range(vector_size):
        value = sum(vector[i] for vector in weighted_vectors) / total_weight
        user_vector.append(value)

    return user_vector, interacted_movie_ids


def get_personalized_recommendations(
    session: Session,
    user_id: str,
    limit: int = 10,
    days: int = 7,
):
    events = get_recent_user_events(
        session=session,
        user_id=user_id,
        days=days,
    )

    user_vector, interacted_movie_ids = build_user_profile_vector(events)

    if user_vector is None:
        return {
            "recommendation_type": "cold_start",
            "days": days,
            "message": "Not enough recent activity. View, rate, comment, or add movies to your watchlist to get personalized recommendations.",
            "items": [],
        }

    qdrant_limit = limit + len(interacted_movie_ids) + 20

    results = search_movies_by_vector(
        vector=user_vector,
        limit=qdrant_limit,
    )

    filtered_results = []

    for result in results:
        movie_id = result.payload.get("movie_id")

        if not movie_id:
            continue

        # Do not recommend movies the user already interacted with.
        if movie_id in interacted_movie_ids:
            continue

        filtered_results.append(result)

        if len(filtered_results) >= limit:
            break

    if not filtered_results:
        return {
            "recommendation_type": "personalized_recent_activity",
            "days": days,
            "message": "No new recommendations found.",
            "items": [],
        }

    movie_ids = [
        result.payload["movie_id"]
        for result in filtered_results
    ]

    movies = session.exec(
        select(Movie).where(Movie.id.in_(movie_ids))
    ).all()

    movie_map = {movie.id: movie for movie in movies}

    items = []

    for result in filtered_results:
        movie_id = result.payload["movie_id"]
        movie = movie_map.get(movie_id)

        if not movie:
            continue

        items.append(
            {
                "movie_id": movie.id,
                "title": movie.title,
                "overview": movie.overview,
                "poster_url": movie.poster_url,
                "release_year": movie.release_year,
                "average_rating": movie.average_rating,
                "rating_count": movie.rating_count,
                "genres": result.payload.get("genres", []),
                "score": result.score,
                "reason": "Recommended from your recent activity",
            }
        )

    return {
        "recommendation_type": "personalized_recent_activity",
        "days": days,
        "total_recent_events": len(events),
        "items": items,
    }