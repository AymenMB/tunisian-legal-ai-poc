"""
Simplified Quiz Router using in-memory storage and Gemini AI
"""
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import List, Dict
import uuid
from datetime import datetime

from question_generator import question_generator
from config import settings

router = APIRouter()

# In-memory storage (temporary until database is set up)
active_sessions: Dict[str, dict] = {}


class StartQuizRequest(BaseModel):
    category: str
    difficulty: str = "medium"
    questions_count: int = 5


class QuestionResponse(BaseModel):
    question_number: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str


class QuizStartResponse(BaseModel):
    session_id: str
    category: str
    difficulty: str
    questions: List[QuestionResponse]


class SubmitAnswerRequest(BaseModel):
    session_id: str
    question_number: int
    answer: str
    time_taken: int


class AnswerResponse(BaseModel):
    is_correct: bool
    xp_earned: int
    correct_answer: str


@router.post("/start", response_model=QuizStartResponse)
async def start_quiz(request: StartQuizRequest, authorization: str = Header(None)):
    """Start a new quiz session"""
    try:
        # Validate category
        if request.category not in settings.CATEGORIES:
            raise HTTPException(status_code=400, detail="فئة غير صحيحة")

        # Generate questions using Gemini AI
        questions = await question_generator.generate_questions(
            category=request.category,
            difficulty=request.difficulty,
            num_questions=request.questions_count
        )

        if not questions:
            raise HTTPException(status_code=500, detail="فشل في توليد الأسئلة")

        # Create session
        session_id = str(uuid.uuid4())
        active_sessions[session_id] = {
            "category": request.category,
            "difficulty": request.difficulty,
            "questions": questions,
            "answers": {},
            "correct_count": 0,
            "started_at": datetime.now().isoformat(),
        }

        # Format questions for response
        question_responses = []
        for i, q in enumerate(questions, 1):
            # Handle both shuffled_answers and options formats
            if "shuffled_answers" in q:
                options = {
                    "A": q["shuffled_answers"][0],
                    "B": q["shuffled_answers"][1],
                    "C": q["shuffled_answers"][2],
                    "D": q["shuffled_answers"][3],
                }
                # Correct answer is at correct_answer_index
                answer_keys = ["A", "B", "C", "D"]
                q["correct_answer"] = answer_keys[q["correct_answer_index"]]
            else:
                options = q.get("options", {})
            
            question_responses.append(QuestionResponse(
                question_number=i,
                question_text=q["question"],
                option_a=options.get("A", ""),
                option_b=options.get("B", ""),
                option_c=options.get("C", ""),
                option_d=options.get("D", ""),
            ))

        return QuizStartResponse(
            session_id=session_id,
            category=request.category,
            difficulty=request.difficulty,
            questions=question_responses
        )

    except Exception as e:
        print(f"Error starting quiz: {str(e)}")
        raise HTTPException(status_code=500, detail=f"حدث خطأ: {str(e)}")


@router.post("/answer", response_model=AnswerResponse)
async def submit_answer(request: SubmitAnswerRequest, authorization: str = Header(None)):
    """Submit answer for a question"""
    try:
        # Get session
        session = active_sessions.get(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="جلسة غير موجودة")

        # Get question
        if request.question_number < 1 or request.question_number > len(session["questions"]):
            raise HTTPException(status_code=400, detail="رقم سؤال غير صحيح")

        question = session["questions"][request.question_number - 1]
        correct_answer = question["correct_answer"]
        is_correct = request.answer.upper() == correct_answer.upper()

        # Calculate XP
        xp_earned = 0
        if is_correct:
            xp_earned = settings.XP_PER_CORRECT_ANSWER
            # Speed bonus
            if request.time_taken < 10:
                xp_earned += settings.XP_BONUS_SPEED
            session["correct_count"] += 1

        # Store answer
        session["answers"][request.question_number] = {
            "answer": request.answer,
            "is_correct": is_correct,
            "xp_earned": xp_earned,
            "time_taken": request.time_taken
        }

        return AnswerResponse(
            is_correct=is_correct,
            xp_earned=xp_earned,
            correct_answer=correct_answer
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error submitting answer: {str(e)}")
        raise HTTPException(status_code=500, detail=f"حدث خطأ: {str(e)}")


@router.post("/complete/{session_id}")
async def complete_quiz(session_id: str, authorization: str = Header(None)):
    """Complete quiz and calculate final results"""
    try:
        # Get session
        session = active_sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="جلسة غير موجودة")

        # Calculate total XP
        total_xp = sum(
            answer["xp_earned"]
            for answer in session["answers"].values()
        )

        # Calculate accuracy
        total_questions = len(session["questions"])
        accuracy = (session["correct_count"] / total_questions * 100) if total_questions > 0 else 0

        # Calculate level (100 XP per level)
        current_total_xp = total_xp  # In real app, add to user's existing XP
        new_level = (current_total_xp // settings.XP_PER_LEVEL) + 1
        xp_for_next_level = settings.XP_PER_LEVEL

        results = {
            "session_id": session_id,
            "category": session["category"],
            "correct_answers": session["correct_count"],
            "total_questions": total_questions,
            "xp_earned": total_xp,
            "accuracy": accuracy,
            "new_level": new_level,
            "total_xp": current_total_xp,
            "xp_for_next_level": xp_for_next_level
        }

        return results

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error completing quiz: {str(e)}")
        raise HTTPException(status_code=500, detail=f"حدث خطأ: {str(e)}")


@router.get("/results/{session_id}")
async def get_results(session_id: str, authorization: str = Header(None)):
    """Get quiz results"""
    try:
        session = active_sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="جلسة غير موجودة")

        # Calculate results (same as complete)
        total_xp = sum(
            answer["xp_earned"]
            for answer in session["answers"].values()
        )

        total_questions = len(session["questions"])
        accuracy = (session["correct_count"] / total_questions * 100) if total_questions > 0 else 0

        current_total_xp = total_xp
        new_level = (current_total_xp // settings.XP_PER_LEVEL) + 1
        xp_for_next_level = settings.XP_PER_LEVEL

        return {
            "session_id": session_id,
            "category": session["category"],
            "correct_answers": session["correct_count"],
            "total_questions": total_questions,
            "xp_earned": total_xp,
            "accuracy": accuracy,
            "new_level": new_level,
            "total_xp": current_total_xp,
            "xp_for_next_level": xp_for_next_level
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error getting results: {str(e)}")
        raise HTTPException(status_code=500, detail=f"حدث خطأ: {str(e)}")
