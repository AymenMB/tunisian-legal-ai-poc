"""
Database models using SQLAlchemy
"""
from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, Text, DECIMAL, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import uuid

Base = declarative_base()


def generate_uuid():
    return str(uuid.uuid4())


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100))
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    total_xp = Column(Integer, default=0)
    level = Column(Integer, default=1)
    streak_days = Column(Integer, default=0)
    last_activity_date = Column(DateTime(timezone=True))
    
    # Relationships
    quiz_sessions = relationship("QuizSession", back_populates="user")
    user_progress = relationship("UserProgress", back_populates="user")
    user_answers = relationship("UserAnswer", back_populates="user")


class QuizSession(Base):
    """Quiz session model"""
    __tablename__ = "quiz_sessions"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    category = Column(String(100), nullable=False)
    difficulty = Column(String(20), default="medium")  # easy, medium, hard
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    total_questions = Column(Integer, nullable=False)
    correct_answers = Column(Integer, default=0)
    xp_earned = Column(Integer, default=0)
    status = Column(String(50), default="in_progress")  # in_progress, completed, abandoned
    
    # Relationships
    user = relationship("User", back_populates="quiz_sessions")
    user_answers = relationship("UserAnswer", back_populates="quiz_session")


class GeneratedQuestion(Base):
    """Generated question cache model"""
    __tablename__ = "generated_questions"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    category = Column(String(100), nullable=False, index=True)
    question_text = Column(Text, nullable=False)
    correct_answer = Column(Text, nullable=False)
    wrong_answers = Column(JSON, nullable=False)  # Array of 3 wrong answers
    explanation = Column(Text)
    difficulty = Column(String(20), default="medium")
    source_chunk_id = Column(String(100))  # ID from RAG system
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    times_used = Column(Integer, default=0)
    
    # Relationships
    user_answers = relationship("UserAnswer", back_populates="question")


class UserAnswer(Base):
    """User answer model"""
    __tablename__ = "user_answers"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    session_id = Column(String, ForeignKey("quiz_sessions.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    question_id = Column(String, ForeignKey("generated_questions.id"), nullable=False)
    user_answer = Column(Text, nullable=False)
    is_correct = Column(Boolean, nullable=False)
    answered_at = Column(DateTime(timezone=True), server_default=func.now())
    time_taken_seconds = Column(Integer)  # Time taken to answer
    
    # Relationships
    quiz_session = relationship("QuizSession", back_populates="user_answers")
    user = relationship("User", back_populates="user_answers")
    question = relationship("GeneratedQuestion", back_populates="user_answers")


class UserProgress(Base):
    """User progress per category model"""
    __tablename__ = "user_progress"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    category = Column(String(100), nullable=False)
    questions_answered = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    accuracy_percentage = Column(DECIMAL(5, 2), default=0.0)
    xp_earned = Column(Integer, default=0)
    last_quiz_date = Column(DateTime(timezone=True))
    
    # Relationships
    user = relationship("User", back_populates="user_progress")
    
    __table_args__ = (
        {'schema': 'public'}
    )
