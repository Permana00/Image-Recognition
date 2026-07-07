# pyrefly: ignore [missing-import]
from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base
import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)

class ApiKey(Base):
    __tablename__ = "api_keys"
    id = Column(Integer, primary_key=True, index=True)
    hashed_key = Column(String, unique=True, index=True)
    prefix = Column(String)
    name = Column(String)
    data_format = Column(String, default="Raw Text") # "Raw Text" or "SG Home Number"
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
