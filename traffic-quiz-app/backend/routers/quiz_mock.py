"""
Mock Quiz Router - Works without Gemini API for testing
"""
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import List
import uuid
from datetime import datetime
import random

from config import settings

router = APIRouter()

# In-memory storage
active_sessions = {}
# Store completed quiz history: user_id -> list of quiz results
quiz_history = {}
# Store user stats: user_id -> stats dict
user_stats = {}

# Mock questions database
MOCK_QUESTIONS = {
    "traffic_violation": [
        {
            "question": "ما هي الغرامة المالية عند تجاوز السرعة بأكثر من 20 كم/س داخل المدينة؟",
            "correct_answer": "200 دينار",
            "wrong_answers": ["100 دينار", "300 دينار", "500 دينار"],
            "explanation": "حسب قانون المرور التونسي، تجاوز السرعة بأكثر من 20 كم/س يعاقب بغرامة 200 دينار"
        },
        {
            "question": "كم عدد النقاط التي يتم سحبها عند عدم احترام إشارة المرور الحمراء؟",
            "correct_answer": "4 نقاط",
            "wrong_answers": ["2 نقطة", "3 نقاط", "5 نقاط"],
            "explanation": "عدم احترام الإشارة الحمراء يؤدي إلى سحب 4 نقاط من رخصة السياقة"
        },
        {
            "question": "ما هي المدة القانونية لتجديد رخصة السياقة؟",
            "correct_answer": "كل 5 سنوات",
            "wrong_answers": ["كل 3 سنوات", "كل 10 سنوات", "كل سنة"],
            "explanation": "يجب تجديد رخصة السياقة كل 5 سنوات حسب القانون التونسي"
        },
        {
            "question": "ما هو الحد الأدنى للمسافة الآمنة بين السيارات على الطريق السريع؟",
            "correct_answer": "50 متر",
            "wrong_answers": ["20 متر", "30 متر", "100 متر"],
            "explanation": "المسافة الآمنة الدنيا بين السيارات هي 50 متر على الطرق السريعة"
        },
        {
            "question": "متى يكون استعمال المنبه ممنوعا؟",
            "correct_answer": "من 8 مساءً إلى 6 صباحاً في المدن",
            "wrong_answers": ["في أي وقت", "فقط أثناء الليل", "لا يوجد منع"],
            "explanation": "استعمال المنبه ممنوع من 8 مساءً إلى 6 صباحاً في المناطق السكنية"
        }
    ],
    "felony": [
        {
            "question": "ما هي العقوبة القصوى للسياقة تحت تأثير الكحول؟",
            "correct_answer": "السجن لمدة سنة وغرامة 1000 دينار",
            "wrong_answers": ["غرامة 500 دينار فقط", "سحب الرخصة لمدة شهر", "غرامة 200 دينار"],
            "explanation": "السياقة تحت تأثير الكحول تعتبر جنحة تصل عقوبتها إلى سنة سجن وغرامة 1000 دينار"
        },
        {
            "question": "ما هي عقوبة التسبب في حادث مروري أدى إلى وفاة؟",
            "correct_answer": "السجن من 2 إلى 5 سنوات",
            "wrong_answers": ["غرامة مالية فقط", "السجن 6 أشهر", "سحب الرخصة فقط"],
            "explanation": "التسبب في حادث مميت يعاقب بالسجن من 2 إلى 5 سنوات حسب الظروف"
        },
        {
            "question": "ما هو الحكم القانوني عند الفرار من مكان الحادث؟",
            "correct_answer": "السجن حتى 5 سنوات",
            "wrong_answers": ["غرامة 500 دينار", "سحب الرخصة شهرين", "غرامة 100 دينار"],
            "explanation": "الفرار من مكان الحادث جريمة تعاقب بالسجن حتى 5 سنوات"
        },
        {
            "question": "ما هي عقوبة قيادة مركبة بدون رخصة سياقة؟",
            "correct_answer": "السجن من شهر إلى سنة وغرامة",
            "wrong_answers": ["غرامة 100 دينار فقط", "سحب المركبة", "لا توجد عقوبة"],
            "explanation": "القيادة بدون رخصة جنحة تعاقب بالسجن من شهر إلى سنة"
        },
        {
            "question": "ما هي عقوبة السرعة الجنونية (تجاوز 50 كم/س عن السرعة المسموحة)؟",
            "correct_answer": "السجن وسحب الرخصة نهائياً",
            "wrong_answers": ["غرامة 500 دينار", "سحب نقطتين", "تحذير شفوي"],
            "explanation": "السرعة الجنونية تعتبر جنحة تؤدي إلى السجن وسحب الرخصة"
        }
    ],
    "license_suspension": [
        {
            "question": "متى يتم سحب رخصة السياقة بصفة نهائية؟",
            "correct_answer": "عند فقدان جميع النقاط (12 نقطة)",
            "wrong_answers": ["بعد 3 مخالفات", "بعد حادث واحد", "لا يمكن السحب النهائي"],
            "explanation": "الرخصة تسحب نهائياً عند فقدان كل النقاط الـ12"
        },
        {
            "question": "كم تستغرق مدة سحب الرخصة عند السياقة تحت تأثير المخدرات؟",
            "correct_answer": "من سنة إلى 3 سنوات",
            "wrong_answers": ["شهر واحد", "6 أشهر", "أسبوعين"],
            "explanation": "السياقة تحت تأثير المخدرات تؤدي لسحب الرخصة من سنة إلى 3 سنوات"
        },
        {
            "question": "ما هي المدة الدنيا لسحب الرخصة عند التسبب في حادث خطير؟",
            "correct_answer": "6 أشهر",
            "wrong_answers": ["شهر واحد", "سنة", "أسبوعين"],
            "explanation": "الحوادث الخطيرة تؤدي لسحب الرخصة مدة دنيا 6 أشهر"
        },
        {
            "question": "هل يمكن استرجاع الرخصة بعد السحب النهائي؟",
            "correct_answer": "نعم، بعد اجتياز امتحان جديد",
            "wrong_answers": ["لا، نهائياً", "نعم، تلقائياً بعد سنة", "نعم، بدفع غرامة"],
            "explanation": "يمكن استرجاع الرخصة بعد اجتياز الامتحان النظري والعملي من جديد"
        },
        {
            "question": "كم عدد النقاط الأولية في رخصة السياقة؟",
            "correct_answer": "12 نقطة",
            "wrong_answers": ["10 نقاط", "15 نقطة", "20 نقطة"],
            "explanation": "كل رخصة سياقة جديدة تحتوي على 12 نقطة"
        }
    ],
    "road_property_crime": [
        {
            "question": "ما هي عقوبة إتلاف إشارات المرور؟",
            "correct_answer": "السجن والتعويض المالي",
            "wrong_answers": ["غرامة 50 دينار", "تحذير فقط", "لا توجد عقوبة"],
            "explanation": "إتلاف إشارات المرور جريمة تعاقب بالسجن والتعويض"
        },
        {
            "question": "ما حكم استعمال الطريق لأغراض غير المرور؟",
            "correct_answer": "مخالفة تعاقب بغرامة وإزالة",
            "wrong_answers": ["مسموح", "غرامة بسيطة فقط", "لا يوجد قانون"],
            "explanation": "استعمال الطريق لغير المرور (سوق، مواقف...) مخالفة قانونية"
        },
        {
            "question": "ما عقوبة حفر الطريق بدون ترخيص؟",
            "correct_answer": "غرامة مالية وإصلاح الضرر",
            "wrong_answers": ["تحذير شفوي", "لا توجد عقوبة", "غرامة 10 دينار"],
            "explanation": "حفر الطرق بدون ترخيص يعاقب بغرامة وإجبار على الإصلاح"
        },
        {
            "question": "ما هي العقوبة على رمي النفايات على الطريق؟",
            "correct_answer": "غرامة من 20 إلى 100 دينار",
            "wrong_answers": ["لا توجد عقوبة", "تحذير فقط", "غرامة 5 دينار"],
            "explanation": "رمي النفايات على الطرق مخالفة تعاقب بغرامة من 20 إلى 100 دينار"
        },
        {
            "question": "ما حكم إقامة بناء بالقرب من الطريق بدون ترخيص؟",
            "correct_answer": "هدم البناء وغرامة مالية",
            "wrong_answers": ["مسموح", "غرامة بسيطة", "تحذير"],
            "explanation": "البناء قرب الطرق بدون ترخيص يؤدي للهدم والغرامة"
        }
    ]
}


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
async def start_quiz(request: StartQuizRequest):
    """Start a new quiz session with mock questions"""
    try:
        if request.category not in MOCK_QUESTIONS:
            raise HTTPException(status_code=400, detail="فئة غير صحيحة")

        # Get random questions
        available_questions = MOCK_QUESTIONS[request.category]
        selected_questions = random.sample(available_questions, min(request.questions_count, len(available_questions)))

        # Shuffle answers for each question
        questions_with_shuffled_answers = []
        for q in selected_questions:
            all_answers = [q["correct_answer"]] + q["wrong_answers"]
            random.shuffle(all_answers)
            
            correct_index = all_answers.index(q["correct_answer"])
            answer_keys = ["A", "B", "C", "D"]
            
            questions_with_shuffled_answers.append({
                **q,
                "options": {
                    "A": all_answers[0],
                    "B": all_answers[1],
                    "C": all_answers[2],
                    "D": all_answers[3],
                },
                "correct_answer": answer_keys[correct_index]
            })

        # Create session
        session_id = str(uuid.uuid4())
        active_sessions[session_id] = {
            "category": request.category,
            "difficulty": request.difficulty,
            "questions": questions_with_shuffled_answers,
            "answers": {},
            "correct_count": 0,
            "started_at": datetime.now().isoformat(),
        }

        # Format for response
        question_responses = []
        for i, q in enumerate(questions_with_shuffled_answers, 1):
            question_responses.append(QuestionResponse(
                question_number=i,
                question_text=q["question"],
                option_a=q["options"]["A"],
                option_b=q["options"]["B"],
                option_c=q["options"]["C"],
                option_d=q["options"]["D"],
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
async def submit_answer(request: SubmitAnswerRequest):
    """Submit answer for a question"""
    try:
        session = active_sessions.get(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="جلسة غير موجودة")

        if request.question_number < 1 or request.question_number > len(session["questions"]):
            raise HTTPException(status_code=400, detail="رقم سؤال غير صحيح")

        question = session["questions"][request.question_number - 1]
        correct_answer = question["correct_answer"]
        is_correct = request.answer.upper() == correct_answer.upper()

        # Calculate XP
        xp_earned = 0
        if is_correct:
            xp_earned = settings.XP_PER_CORRECT_ANSWER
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
        session = active_sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="جلسة غير موجودة")

        total_xp = sum(
            answer["xp_earned"]
            for answer in session["answers"].values()
        )

        total_questions = len(session["questions"])
        accuracy = (session["correct_count"] / total_questions * 100) if total_questions > 0 else 0

        current_total_xp = total_xp
        new_level = (current_total_xp // settings.XP_PER_LEVEL) + 1
        xp_for_next_level = settings.XP_PER_LEVEL

        # Store quiz result in history (use session_id as user_id for now)
        user_id = session_id.split('-')[0]  # Simple user tracking
        if user_id not in quiz_history:
            quiz_history[user_id] = []
            user_stats[user_id] = {
                "total_quizzes": 0,
                "total_questions": 0,
                "correct_answers": 0,
                "total_xp": 0,
                "categories": {}
            }
        
        # Add to history
        quiz_result = {
            "session_id": session_id,
            "category": session["category"],
            "correct_answers": session["correct_count"],
            "total_questions": total_questions,
            "xp_earned": total_xp,
            "accuracy": accuracy,
            "completed_at": datetime.now().isoformat()
        }
        quiz_history[user_id].append(quiz_result)
        
        # Update user stats
        stats = user_stats[user_id]
        stats["total_quizzes"] += 1
        stats["total_questions"] += total_questions
        stats["correct_answers"] += session["correct_count"]
        stats["total_xp"] += total_xp
        
        # Update category stats
        category = session["category"]
        if category not in stats["categories"]:
            stats["categories"][category] = {
                "total_questions": 0,
                "correct_answers": 0,
                "xp_earned": 0
            }
        stats["categories"][category]["total_questions"] += total_questions
        stats["categories"][category]["correct_answers"] += session["correct_count"]
        stats["categories"][category]["xp_earned"] += total_xp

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
        print(f"Error completing quiz: {str(e)}")
        raise HTTPException(status_code=500, detail=f"حدث خطأ: {str(e)}")


@router.get("/history")
async def get_quiz_history(authorization: str = Header(None)):
    """Get quiz history for current user"""
    try:
        # For demo, get first user's history
        if not quiz_history:
            return {"history": []}
        
        user_id = list(quiz_history.keys())[0]
        history = quiz_history.get(user_id, [])
        
        return {"history": history[-10:]}  # Return last 10 quizzes
    
    except Exception as e:
        print(f"Error getting history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"حدث خطأ: {str(e)}")


@router.get("/results/{session_id}")
async def get_results(session_id: str):
    """Get quiz results"""
    try:
        session = active_sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="جلسة غير موجودة")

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
