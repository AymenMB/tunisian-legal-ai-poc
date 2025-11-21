"""
Question Generator Service using Gemini AI and RAG
"""
import google.generativeai as genai
from typing import List, Dict, Optional
import json
import random
from config import settings

# Import your existing RAG components
import sys
import os
sys.path.append(os.path.dirname(__file__))
from perfect_rag import GeminiEmbedder, QdrantVectorDB, HybridSearch


class QuestionGenerator:
    """Generate quiz questions using Gemini AI and RAG system"""
    
    def __init__(self):
        # Configure Gemini
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel(settings.CHAT_MODEL)
        
        # Initialize RAG components
        self.embedder = GeminiEmbedder(settings.GOOGLE_API_KEY, settings.EMBEDDING_MODEL)
        self.vectordb = QdrantVectorDB(
            settings.QDRANT_URL,
            settings.QDRANT_API_KEY,
            settings.COLLECTION_NAME
        )
        self.search = HybridSearch(self.embedder, self.vectordb)
    
    async def generate_questions(
        self,
        category: str,
        num_questions: int = 5,
        difficulty: str = "medium"
    ) -> List[Dict]:
        """
        Generate quiz questions for a specific category
        
        Args:
            category: Category type (traffic_violation, felony, etc.)
            num_questions: Number of questions to generate
            difficulty: Difficulty level (easy, medium, hard)
        
        Returns:
            List of question dictionaries
        """
        questions = []
        
        # Search for relevant chunks in the category
        search_query = self._build_search_query(category)
        result = self.search.search(search_query, limit=num_questions * 2)
        
        if not result['results']:
            raise ValueError(f"No content found for category: {category}")
        
        # Generate questions from chunks
        for chunk in result['results'][:num_questions]:
            question = await self._generate_single_question(chunk, difficulty)
            if question:
                questions.append(question)
        
        return questions
    
    def _build_search_query(self, category: str) -> str:
        """Build search query based on category"""
        category_queries = {
            "traffic_violation": "المخالفات المرورية الخطايا",
            "felony": "الجنح والجنايات المرورية السجن",
            "license_suspension": "سحب رخصة السياقة التعليق",
            "road_property_crime": "الاعتداء على الملك العام الطرقات"
        }
        return category_queries.get(category, "قانون المرور")
    
    async def _generate_single_question(
        self,
        chunk: Dict,
        difficulty: str
    ) -> Optional[Dict]:
        """Generate a single QCM question from a chunk"""
        
        prompt = self._build_question_prompt(chunk, difficulty)
        
        try:
            response = self.model.generate_content(prompt)
            question_data = self._parse_question_response(response.text)
            
            if question_data:
                # Add metadata
                question_data['category'] = chunk['doc_type']
                question_data['difficulty'] = difficulty
                question_data['source_chunk_id'] = chunk['id']
                
                return question_data
        
        except Exception as e:
            print(f"Error generating question: {e}")
            return None
    
    def _build_question_prompt(self, chunk: Dict, difficulty: str) -> str:
        """Build the Gemini prompt for question generation"""
        
        difficulty_instructions = {
            "easy": "السؤال يجب أن يكون بسيط ومباشر للمبتدئين",
            "medium": "السؤال يجب أن يكون متوسط الصعوبة ويتطلب فهم جيد",
            "hard": "السؤال يجب أن يكون صعب ويتطلب معرفة عميقة بالتفاصيل"
        }
        
        prompt = f"""أنت خبير في قانون المرور التونسي. اعتمادا على المعلومة التالية:

**الوصف:** {chunk['description']}
**النوع:** {chunk['doc_type_ar']}
"""
        
        if chunk.get('penalty'):
            prompt += f"**العقوبة:** {chunk['penalty']}\n"
        
        if chunk.get('procedures'):
            prompt += f"**الإجراءات:** {', '.join(chunk['procedures'][:3])}\n"
        
        prompt += f"""
**مستوى الصعوبة:** {difficulty_instructions.get(difficulty, '')}

أنشئ سؤال متعدد الخيارات (QCM) باللغة العربية مع:
1. السؤال (واضح ومباشر ويبدأ بـ "ما هي..." أو "ماذا يحدث..." أو "كم...")
2. الإجابة الصحيحة (دقيقة ومختصرة)
3. 3 إجابات خاطئة (معقولة لكن واضحة الخطأ، مع تنوع في المحتوى)
4. شرح للإجابة الصحيحة (2-3 جمل توضح السبب)

**مهم:** الإجابات يجب أن تكون مختصرة (جملة واحدة لكل إجابة)

أجب بصيغة JSON فقط بدون أي نص إضافي:
{{
  "question": "السؤال هنا",
  "correct_answer": "الإجابة الصحيحة",
  "wrong_answers": ["إجابة خاطئة 1", "إجابة خاطئة 2", "إجابة خاطئة 3"],
  "explanation": "الشرح هنا"
}}"""
        
        return prompt
    
    def _parse_question_response(self, response_text: str) -> Optional[Dict]:
        """Parse Gemini response to extract question data"""
        try:
            # Clean the response (remove markdown code blocks if present)
            cleaned = response_text.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            # Parse JSON
            data = json.loads(cleaned)
            
            # Validate required fields
            required_fields = ['question', 'correct_answer', 'wrong_answers', 'explanation']
            if all(field in data for field in required_fields):
                # Ensure wrong_answers is a list with 3 elements
                if isinstance(data['wrong_answers'], list) and len(data['wrong_answers']) == 3:
                    return data
            
            return None
        
        except json.JSONDecodeError:
            print(f"Failed to parse JSON from response: {response_text[:100]}...")
            return None
    
    def shuffle_answers(self, question: Dict) -> Dict:
        """Shuffle correct and wrong answers and return with answer key"""
        all_answers = [question['correct_answer']] + question['wrong_answers']
        random.shuffle(all_answers)
        
        # Find correct answer index
        correct_index = all_answers.index(question['correct_answer'])
        
        return {
            **question,
            'shuffled_answers': all_answers,
            'correct_answer_index': correct_index
        }


# Global instance
question_generator = QuestionGenerator()
