from sqlalchemy import create_engine, Column, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel
from typing import Optional
from config import DATABASE_URL

Base = declarative_base()


class Noda(Base):
    __tablename__ = "nodas"
    id = Column(Text, primary_key=True)
    telegram_id = Column(Text, nullable=False)
    noda_id = Column(Text, nullable=True)
    noda_fullname = Column(Text, nullable=False)
    noda_shortname = Column(Text, nullable=False)
    geo = Column(Text, nullable=True)
    registration_date = Column(DateTime, nullable=True)


class NodaCreate(BaseModel):
    telegram_id: str
    noda_id: Optional[str] = None
    noda_fullname: str
    noda_shortname: str
    geo: Optional[str] = None


class NodaUpdate(BaseModel):
    id: str
    noda_id: Optional[str] = None
    noda_fullname: Optional[str] = None
    noda_shortname: Optional[str] = None
    geo: Optional[str] = None


class NodaDelete(BaseModel):
    id: str


engine = create_engine(DATABASE_URL)

Base.metadata.create_all(bind=engine)
