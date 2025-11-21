"""
Quiz Router - Start quiz, submit answers, calculate XP
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from database import get_db
from models import User, QuizSession, GeneratedQuestion, UserAnswer, UserProgress
from routers.auth import get_current_user
from question_generator import question_generator
from config import settings

router = APIRouter()


# Pydantic models
class StartQuizRequest(BaseModel):
    category: str
    difficulty: str = "medium"
    num_questions: int = 5


class QuestionResponse(BaseModel):
    id: str
    question_text: str
    shuffled_answers: List[str]
    difficulty: str

    class Config:
        from_attributes = True


class QuizStartResponse(BaseModel):
    session_id: str
    category: str
    questions: List[QuestionResponse]


class SubmitAnswerRequest(BaseModel):
    session_id: str
    question_id: str
    user_answer: str
    time_taken_seconds: Optional[int] = None


class AnswerFeedback(BaseModel):
    is_correct: bool
    correct_answer: str
    explanation: str
    xp_earned: int


class CompleteQuizResponse(BaseModel):
    total_questions: int
    correct_answers: int
    accuracy: float
    total_xp_earned: int
    new_level: int
    level_up: bool


@router.post("/start", response_model=QuizStartResponse)
async def start_quiz(
    request: StartQuizRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start a new quiz session"""
    
    # Validate category
    if request.category not in settings.CATEGORIES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="فئة غير صالحة"
        )
    
    # Generate questions
    try:
        questions = await question_generator.generate_questions(
            category=request.category,
            num_questions=request.num_questions,
            difficulty=request.difficulty
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"فشل توليد الأسئلة: {str(e)}"
        )
    
    # Create quiz session
    session = QuizSession(
        user_id=current_user.id,
        category=request.category,
        difficulty=request.difficulty,
        total_questions=len(questions),
        status="in_progress"
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    
    # Save questions to database
    question_responses = []
    for q_data in questions:
        # Create question in DB
        question = GeneratedQuestion(
            category=q_data['category'],
            question_text=q_data['question'],
            correct_answer=q_data['correct_answer'],
            wrong_answers=q_data['wrong_answers'],
            explanation=q_data.get('explanation', ''),
            difficulty=q_data['difficulty'],
            source_chunk_id=q_data.get('source_chunk_id')
        )
        db.add(question)
        db.flush()
        
        # Shuffle answers
        shuffled = question_generator.shuffle_answers(q_data)
        
        question_responses.append(QuestionResponse(
            id=question.id,
            question_text=question.question_text,
            shuffled_answers=shuffled['shuffled_answers'],
            difficulty=question.difficulty
        ))
    
    db.commit()
    
    return QuizStartResponse(
        session_id=session.id,
        category=session.category,
        questions=question_responses
    )


@router.post("/submit-answer", response_model=AnswerFeedback)
async def submit_answer(
    request: SubmitAnswerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit an answer and get immediate feedback"""
    
    # Get quiz session
    session = db.query(QuizSession).filter(
        QuizSession.id == request.session_id,
        QuizSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="جلسة الاختبار غير موجودة"
        )
    
    # Get question
    question = db.query(GeneratedQuestion).filter(
        GeneratedQuestion.id == request.question_id
    ).first()
    
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="السؤال غير موجود"
        )
    
    # Check if correct
    is_correct = request.user_answer.strip() == question.correct_answer.strip()
    
    # Calculate XP
    xp_earned = 0
    if is_correct:
        xp_earned = settings.XP_PER_CORRECT_ANSWER
        
        # Bonus for speed (if < 10 seconds)
        if request.time_taken_seconds and request.time_taken_seconds < 10:
            xp_earned += settings.XP_BONUS_SPEED
    
    # Save user answer
    user_answer = UserAnswer(
        session_id=session.id,
        user_id=current_user.id,
        question_id=question.id,
        user_answer=request.user_answer,
        is_correct=is_correct,
        time_taken_seconds=request.time_taken_seconds
    )
    db.add(user_answer)
    
    # Update session
    if is_correct:
        session.correct_answers += 1
    session.xp_earned += xp_earned
    
    # Update question usage
    question.times_used += 1
    
    db.commit()
    
    return AnswerFeedback(
        is_correct=is_correct,
        correct_answer=question.correct_answer,
        explanation=question.explanation or "",
        xp_earned=xp_earned
    )


@router.post("/complete/{session_id}", response_model=CompleteQuizResponse)
async def complete_quiz(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Complete a quiz session and update user stats"""
    
    # Get quiz session
    session = db.query(QuizSession).filter(
        QuizSession.id == session_id,
        QuizSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="جلسة الاختبار غير موجودة"
        )
    
    # Mark as completed
    session.completed_at = datetime.utcnow()
    session.status = "completed"
    
    # Calculate accuracy
    accuracy = (session.correct_answers / session.total_questions * 100) if session.total_questions > 0 else 0
    
    # Update user XP and level
    old_level = current_user.level
    current_user.total_xp += session.xp_earned
    new_level = (current_user.total_xp // settings.XP_PER_LEVEL) + 1
    current_user.level = new_level
    current_user.last_activity_date = datetime.utcnow()
    
    # Update category progress
    progress = db.query(UserProgress).filter(
        UserProgress.user_id == current_user.id,
        UserProgress.category == session.category
    ).first()
    
    if not progress:
        progress = UserProgress(
            user_id=current_user.id,
            category=session.category,
            questions_answered=0,
            correct_answers=0,
            xp_earned=0
        )
        db.add(progress)
    
    progress.questions_answered += session.total_questions
    progress.correct_answers += session.correct_answers
    progress.accuracy_percentage = (progress.correct_answers / progress.questions_answered * 100)
    progress.xp_earned += session.xp_earned
    progress.last_quiz_date = datetime.utcnow()
    
    db.commit()
    
    return CompleteQuizResponse(
        total_questions=session.total_questions,
        correct_answers=session.correct_answers,
        accuracy=accuracy,
        total_xp_earned=session.xp_earned,
        new_level=new_level,
        level_up=(new_level > old_level)
    )
