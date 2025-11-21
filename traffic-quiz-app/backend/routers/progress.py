"""
Progress Router - Get user statistics and progress
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal

from database import get_db
from models import User, UserProgress, QuizSession
from routers.auth import get_current_user

router = APIRouter()


# Pydantic models
class CategoryProgressResponse(BaseModel):
    category: str
    category_name_ar: str
    questions_answered: int
    correct_answers: int
    accuracy_percentage: float
    xp_earned: int
    last_quiz_date: Optional[str]

    class Config:
        from_attributes = True


class UserStatsResponse(BaseModel):
    total_xp: int
    level: int
    streak_days: int
    total_quizzes: int
    total_questions_answered: int
    total_correct_answers: int
    overall_accuracy: float


class ProgressResponse(BaseModel):
    user_stats: UserStatsResponse
    progress: List[CategoryProgressResponse]


@router.get("", response_model=ProgressResponse)
async def get_user_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's overall progress and category breakdown"""
    
    # Get category progress
    progress_list = db.query(UserProgress).filter(
        UserProgress.user_id == current_user.id
    ).all()
    
    # Get quiz session stats
    total_quizzes = db.query(func.count(QuizSession.id)).filter(
        QuizSession.user_id == current_user.id,
        QuizSession.status == "completed"
    ).scalar() or 0
    
    # Calculate overall stats
    total_questions = sum(p.questions_answered for p in progress_list)
    total_correct = sum(p.correct_answers for p in progress_list)
    overall_accuracy = (total_correct / total_questions * 100) if total_questions > 0 else 0
    
    # Format category progress
    from config import settings
    category_progress = []
    for progress in progress_list:
        category_info = settings.CATEGORIES.get(progress.category, {})
        category_progress.append(CategoryProgressResponse(
            category=progress.category,
            category_name_ar=category_info.get("name_ar", progress.category),
            questions_answered=progress.questions_answered,
            correct_answers=progress.correct_answers,
            accuracy_percentage=float(progress.accuracy_percentage),
            xp_earned=progress.xp_earned,
            last_quiz_date=progress.last_quiz_date.isoformat() if progress.last_quiz_date else None
        ))
    
    user_stats = UserStatsResponse(
        total_xp=current_user.total_xp,
        level=current_user.level,
        streak_days=current_user.streak_days,
        total_quizzes=total_quizzes,
        total_questions_answered=total_questions,
        total_correct_answers=total_correct,
        overall_accuracy=overall_accuracy
    )
    
    return ProgressResponse(
        user_stats=user_stats,
        progress=category_progress
    )


@router.get("/category/{category}")
async def get_category_progress(
    category: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get detailed progress for a specific category"""
    
    progress = db.query(UserProgress).filter(
        UserProgress.user_id == current_user.id,
        UserProgress.category == category
    ).first()
    
    if not progress:
        return {
            "category": category,
            "questions_answered": 0,
            "correct_answers": 0,
            "accuracy_percentage": 0,
            "xp_earned": 0
        }
    
    return {
        "category": progress.category,
        "questions_answered": progress.questions_answered,
        "correct_answers": progress.correct_answers,
        "accuracy_percentage": float(progress.accuracy_percentage),
        "xp_earned": progress.xp_earned,
        "last_quiz_date": progress.last_quiz_date.isoformat() if progress.last_quiz_date else None
    }
