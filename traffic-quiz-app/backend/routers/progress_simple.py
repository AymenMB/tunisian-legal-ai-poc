"""
Progress Router - Returns real-time stats from quiz sessions
"""
from fastapi import APIRouter, Header
from pydantic import BaseModel
from typing import List

router = APIRouter()


class CategoryProgress(BaseModel):
    category: str
    name_ar: str
    total_questions: int
    correct_answers: int
    accuracy: float
    xp_earned: int


class UserProgressResponse(BaseModel):
    level: int
    total_xp: int
    xp_for_next_level: int
    total_quizzes: int
    current_streak: int
    categories: List[CategoryProgress]


@router.get("/", response_model=UserProgressResponse)
async def get_user_progress(authorization: str = Header(None)):
    """Get user progress - Returns data from quiz_mock storage"""
    # Import here to avoid circular dependency
    from routers.quiz_mock import user_stats
    
    # Get first user's stats (for demo)
    if not user_stats:
        return UserProgressResponse(
            level=1,
            total_xp=0,
            xp_for_next_level=100,
            total_quizzes=0,
            current_streak=0,
            categories=[
                CategoryProgress(
                    category="traffic_violation",
                    name_ar="المخالفات المرورية",
                    total_questions=0,
                    correct_answers=0,
                    accuracy=0.0,
                    xp_earned=0
                ),
                CategoryProgress(
                    category="felony",
                    name_ar="الجنح والجنايات",
                    total_questions=0,
                    correct_answers=0,
                    accuracy=0.0,
                    xp_earned=0
                ),
                CategoryProgress(
                    category="license_suspension",
                    name_ar="سحب رخصة السياقة",
                    total_questions=0,
                    correct_answers=0,
                    accuracy=0.0,
                    xp_earned=0
                ),
                CategoryProgress(
                    category="road_property_crime",
                    name_ar="جرائم الملك العام",
                    total_questions=0,
                    correct_answers=0,
                    accuracy=0.0,
                    xp_earned=0
                ),
            ]
        )
    
    user_id = list(user_stats.keys())[0]
    stats = user_stats[user_id]
    
    # Calculate overall accuracy
    overall_accuracy = (stats["correct_answers"] / stats["total_questions"] * 100) if stats["total_questions"] > 0 else 0
    
    # Calculate level
    level = (stats["total_xp"] // 100) + 1
    
    # Build category progress
    category_names = {
        "traffic_violation": "المخالفات المرورية",
        "felony": "الجنح والجنايات",
        "license_suspension": "سحب رخصة السياقة",
        "road_property_crime": "جرائم الملك العام"
    }
    
    categories = []
    for category_id, name_ar in category_names.items():
        cat_stats = stats["categories"].get(category_id, {
            "total_questions": 0,
            "correct_answers": 0,
            "xp_earned": 0
        })
        accuracy = (cat_stats["correct_answers"] / cat_stats["total_questions"] * 100) if cat_stats["total_questions"] > 0 else 0
        
        categories.append(CategoryProgress(
            category=category_id,
            name_ar=name_ar,
            total_questions=cat_stats["total_questions"],
            correct_answers=cat_stats["correct_answers"],
            accuracy=accuracy,
            xp_earned=cat_stats["xp_earned"]
        ))
    
    return UserProgressResponse(
        level=level,
        total_xp=stats["total_xp"],
        xp_for_next_level=100,
        total_quizzes=stats["total_quizzes"],
        current_streak=0,
        categories=categories
    )
