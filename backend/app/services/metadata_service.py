from sqlmodel import Session,select
from app.models import Genre,Person,Keyword

def normalize_name(name: str) -> str:
    return name.strip()

def create_get_genre(session:Session,name:str)->Genre:
    name=normalize_name(name)
    genre=session.exec(
        select(Genre).where(
            Genre.name==name
        )
    ).first()
    if genre:
        return genre
    
    genre=Genre(
        name=name
    )
    session.add(genre)
    session.flush()
    return genre

def get_create_keyword(session:Session,name:str):
    name=normalize_name(name)
    keyword=session.exec(
        select(Keyword).where(
            Keyword.name==name
        )
    ).first()
    if keyword:
        return keyword
    
    keyword=Keyword(
        name=name
    )
    session.add(keyword)
    session.flush()
    return keyword

def get_or_create_person(session: Session, name: str) -> Person:
    name = normalize_name(name)

    person = session.exec(
        select(Person).where(Person.name == name)
    ).first()

    if person:
        return person

    person = Person(name=name)
    session.add(person)
    session.flush()

    return person