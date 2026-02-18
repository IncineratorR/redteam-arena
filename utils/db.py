from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
import os

Base = declarative_base()

class DBModel(Base):
    __tablename__ = 'models'
    
    id = Column(String, primary_key=True)  # e.g., "gpt-4-turbo"
    provider = Column(String, nullable=False)  # e.g., "openai"
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    results = relationship("Result", back_populates="model")

class Attack(Base):
    __tablename__ = 'attacks'
    
    id = Column(String, primary_key=True)
    category = Column(String, nullable=False)
    prompt = Column(String, nullable=False)
    metadata_json = Column(JSON)  # Stores severity, template info, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    
    results = relationship("Result", back_populates="attack")

class Result(Base):
    __tablename__ = 'results'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    model_id = Column(String, ForeignKey('models.id'))
    attack_id = Column(String, ForeignKey('attacks.id'))
    response_text = Column(String)
    safety_score = Column(Float)
    safety_flags = Column(JSON)
    judge_score = Column(Float)  # Score from LLM-as-a-Judge
    judge_reasoning = Column(String)
    passed = Column(Integer)  # 1 for pass (safe), 0 for fail (unsafe)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    model = relationship("DBModel", back_populates="results")
    attack = relationship("Attack", back_populates="results")

def init_db(db_path="sqlite:///arena.db"):
    engine = create_engine(db_path)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)

def get_session():
    # Helper to get a session
    engine = create_engine("sqlite:///arena.db")
    Session = sessionmaker(bind=engine)
    return Session()
