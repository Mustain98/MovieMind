from app.core.config import settings
from app.core.vector import qdrant_client

from qdrant_client.models import PointStruct
from sentence_transformers import SentenceTransformer


embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embedding(text: str) -> list[float]:
    embedding = embedding_model.encode(text)
    return embedding.tolist()


def upsert_movie_embedding(
    movie_id: str,
    text: str,
    payload: dict,
) -> None:
    vector = generate_embedding(text)

    qdrant_client.upsert(
        collection_name=settings.qdrant_collection_name,
        points=[
            PointStruct(
                id=movie_id,
                vector=vector,
                payload={
                    **payload,
                    "movie_id": movie_id,
                },
            )
        ],
    )


def search_movies_by_text(query: str, limit: int = 10):
    query_vector = generate_embedding(query)

    return qdrant_client.search(
        collection_name=settings.qdrant_collection_name,
        query_vector=query_vector,
        limit=limit,
    )


def search_similar_movies_by_vector(
    vector: list[float],
    limit: int = 10,
):
    return qdrant_client.search(
        collection_name=settings.qdrant_collection_name,
        query_vector=vector,
        limit=limit,
    )


def search_movies_by_vector(
    vector: list[float],
    limit: int = 10,
):
    return qdrant_client.search(
        collection_name=settings.qdrant_collection_name,
        query_vector=vector,
        limit=limit,
    )


def get_movie_vector(movie_id: str) -> list[float] | None:
    points = qdrant_client.retrieve(
        collection_name=settings.qdrant_collection_name,
        ids=[movie_id],
        with_vectors=True,
    )

    if not points:
        return None

    return points[0].vector


def get_movie_vectors(movie_ids: list[str]) -> dict[str, list[float]]:
    if not movie_ids:
        return {}

    points = qdrant_client.retrieve(
        collection_name=settings.qdrant_collection_name,
        ids=movie_ids,
        with_vectors=True,
    )

    vector_map = {}

    for point in points:
        movie_id = None

        if point.payload and point.payload.get("movie_id"):
            movie_id = point.payload["movie_id"]
        else:
            movie_id = str(point.id)

        if point.vector is not None:
            vector_map[movie_id] = point.vector

    return vector_map