from sqlmodel import Session,select
from sqlalchemy import func
from datetime import datetime,timezone,timedelta
from app.models import Movie


def get_new_releases(session: Session, limit: int = 10, skip: int = 0):
    statement = (
        select(Movie)
        .where(Movie.is_active == True)
        .order_by(Movie.release_year.desc(), Movie.created_at.desc())
        .offset(skip)
        .limit(limit)
    )

    return session.exec(statement).all()

def get_top_rated_movies(session:Session,limit: int=10, skip:int=10):
    rating_score=(Movie.average_rating+func.log(1+Movie.rating_count))
    statement = (
        select(Movie)
        .where(Movie.is_active==True)
        .order_by(rating_score.desc())
        .offset(skip)
        .limit(limit)
    )

    return session.exec(statement).all()

def get_popular_movies(session:Session,limit:int=10,skip:int=0):
    statement=(
        select(Movie)
        .where(Movie.is_active)
        .order_by(Movie.popularity_score.desc())
        .offset(skip)
        .limit(limit)
    )
    return session.exec(statement).all()

def get_trending_movies(session: Session, limit: int = 10, skip: int = 0):
    trending_days = 7
    since = datetime.now(timezone.utc) - timedelta(days=trending_days)

    statement = (
        select(Movie)
        .where(Movie.is_active == True)
        .where(Movie.created_at >= since)
        .order_by(Movie.popularity_score.desc(), Movie.view_count.desc())
        .offset(skip)
        .limit(limit)
    )

    return session.exec(statement).all()

