"""
Streamlit Chatbot - Perfect RAG with Gemini 2.5 Pro + Smart Clarification
Acts as a real Tunisian traffic lawyer with context understanding
"""
import streamlit as st
import google.generativeai as genai
from perfect_rag import GeminiEmbedder, QdrantVectorDB, HybridSearch
from perfect_rag.config import *

# Page config
st.set_page_config(
    page_title="محامي المرور التونسي 🚗",
    page_icon="⚖️",
    layout="wide"
)

# Custom CSS for RTL and Arabic fonts
st.markdown("""
<style>
    .main {
        direction: rtl;
        text-align: right;
    }
    .stTextInput input, .stTextArea textarea {
        direction: rtl;
        text-align: right;
    }
    .stMarkdown {
        direction: rtl;
        text-align: right;
    }
    h1, h2, h3 {
        direction: rtl;
        text-align: right;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def init_rag():
    """Initialize RAG components (cached)"""
    embedder = GeminiEmbedder(GEMINI_API_KEY, EMBEDDING_MODEL)
    vectordb = QdrantVectorDB(QDRANT_URL, QDRANT_API_KEY, COLLECTION_NAME)
    search = HybridSearch(embedder, vectordb)
    
    # Initialize Gemini chat models
    genai.configure(api_key=GEMINI_API_KEY)
    reasoning_model = genai.GenerativeModel(REASONING_MODEL)  # Gemini 2.5 Pro
    
    return search, reasoning_model


def analyze_and_clarify_question(question: str, reasoning_model) -> dict:
    """
    Step 1: Analyze question and detect if clarification is needed
    """
    
    clarification_prompt = f"""أنت محامي تونسي متخصص في قانون المرور. مهمتك تحليل سؤال المستخدم بعمق.

**السؤال الأصلي:**
{question}

**مهمتك:**
1. حلل السؤال بعمق وافهم السياق الكامل
2. حدد إذا كان السؤال غامضاً أو يحتاج توضيح
3. حدد الفرق بين:
   - طريق عادي في المدينة (مخالفة بسيطة، خطية 60 دينار)
   - طريق سيارة/أوتوروت (جنحة خطيرة، سجن + خطية 200-500 دينار + سحب رخصة)

**حالات تحتاج توضيح:**
- "الاتجاه المعاكس" أو "السير في الاتجاه المعاكس" بدون تحديد نوع الطريق
- أي سؤال عام عن عقوبة بدون تفاصيل كافية

**حالات لا تحتاج توضيح:**
- سؤال يذكر "في المدينة" أو "في وسط المدينة" → طريق عادي
- سؤال يذكر "طريق سيارة" أو "أوتوروت" → طريق سيارة

**أجب بالصيغة التالية:**

NEEDS_CLARIFICATION: [YES/NO]

ANALYSIS: [شرح تحليلك]

CLARIFICATION_QUESTION: [إذا YES، اكتب سؤال توضيحي. إذا NO، اكتب "لا يوجد"]

REFINED_QUERY: [صيغة محسنة للبحث]

DETECTED_CONTEXT: ["طريق عادي" أو "طريق سيارة" أو "غير محدد"]"""

    try:
        response = reasoning_model.generate_content(clarification_prompt)
        text = response.text
        
        needs_clarification = "YES" in text.split("NEEDS_CLARIFICATION:")[1].split("\n")[0].upper()
        analysis = text.split("ANALYSIS:")[1].split("CLARIFICATION_QUESTION:")[0].strip()
        clarification_q = text.split("CLARIFICATION_QUESTION:")[1].split("REFINED_QUERY:")[0].strip()
        refined_query = text.split("REFINED_QUERY:")[1].split("DETECTED_CONTEXT:")[0].strip()
        detected_context = text.split("DETECTED_CONTEXT:")[1].strip()
        
        return {
            'needs_clarification': needs_clarification,
            'clarification_question': clarification_q if clarification_q != "لا يوجد" else None,
            'analysis': analysis,
            'refined_query': refined_query,
            'detected_context': detected_context
        }
        
    except Exception as e:
        return {
            'needs_clarification': False,
            'clarification_question': None,
            'analysis': 'تحليل تلقائي',
            'refined_query': question,
            'detected_context': 'غير محدد'
        }


def format_context(results):
    """Format search results as context for LLM"""
    context_parts = []
    
    for i, res in enumerate(results, 1):
        part = f"### نتيجة {i}: {res['id']}\n"
        part += f"**النوع:** {res['doc_type_ar']}\n"
        part += f"**الوصف:** {res['description']}\n"
        
        if res['penalty']:
            part += f"**العقوبة:** {res['penalty']}\n"
        
        if res['procedures']:
            part += f"**الإجراءات:**\n"
            for proc in res['procedures']:
                part += f"- {proc}\n"
        
        if res['classification']:
            part += f"**الصنف:** {res['classification']}\n"
        
        context_parts.append(part)
    
    return "\n\n".join(context_parts)


def main():
    st.title("⚖️ محامي المرور التونسي 🚗")
    st.markdown("### محامي ذكي يفهم أسئلتك ويعطيك نصائح قانونية دقيقة")
    
    # Initialize session state
    if 'user_context' not in st.session_state:
        st.session_state.user_context = None
    if 'clarification_data' not in st.session_state:
        st.session_state.clarification_data = None
    
    # Initialize RAG
    try:
        search, reasoning_model = init_rag()
        info = search.vectordb.get_collection_info()
        st.success(f"✅ متصل بقاعدة البيانات ({info['points_count']} وثيقة) | 🧠 Gemini 2.5 Pro")
    except Exception as e:
        st.error(f"❌ خطأ في الاتصال بقاعدة البيانات: {e}")
        return
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ الإعدادات")
        num_results = st.slider("عدد النتائج", 1, 10, 3)
        show_analysis = st.checkbox("إظهار التحليل الذكي", value=True)
        show_scores = st.checkbox("إظهار نتائج البحث", value=False)
        
        st.markdown("---")
        st.header("💡 أمثلة")
        if st.button("سرت في الاتجاه المعاكس في المدينة"):
            st.session_state.query = "سرت في الاتجاه المعاكس في المدينة"
            st.session_state.user_context = None
        if st.button("ماذا يحدث عند السير في الاتجاه المعاكس؟"):
            st.session_state.query = "ماذا يحدث عند السير في الاتجاه المعاكس؟"
            st.session_state.user_context = None
        if st.button("السياقة تحت تأثير حالة كحولية"):
            st.session_state.query = "السياقة تحت تأثير حالة كحولية"
            st.session_state.user_context = None
    
    # Main chat interface
    query = st.text_area(
        "اكتب سؤالك هنا:",
        value=st.session_state.get('query', ''),
        placeholder="مثال: لنفترض أنني سرت في الاتجاه المعاكس في مدينة الشابة، ماذا سيحدث لي؟",
        height=100
    )
    
    if query:
        # Step 1: Analyze question if no context yet
        if st.session_state.user_context is None:
            with st.spinner("🧠 جاري تحليل سؤالك بذكاء..."):
                clarification_data = analyze_and_clarify_question(query, reasoning_model)
                st.session_state.clarification_data = clarification_data
                
                if show_analysis:
                    st.info(f"🧠 **التحليل:** {clarification_data['analysis']}")
                    st.info(f"📍 **السياق:** {clarification_data['detected_context']}")
                
                # Ask for clarification if needed
                if clarification_data['needs_clarification'] and clarification_data['clarification_question']:
                    st.warning(f"❓ {clarification_data['clarification_question']}")
                    
                    col1, col2 = st.columns(2)
                    if col1.button("🏙️ طريق عادي في المدينة"):
                        st.session_state.user_context = "طريق عادي"
                        st.rerun()
                    
                    if col2.button("🛣️ طريق سيارة/أوتوروت"):
                        st.session_state.user_context = "طريق سيارة"
                        st.rerun()
                    
                    st.stop()
                
                # No clarification needed
                st.session_state.user_context = clarification_data['detected_context']
        
        # Step 2: Search with refined query
        clarification_data = st.session_state.clarification_data
        user_context = st.session_state.user_context
        final_query = clarification_data['refined_query']
        
        # Update query based on context
        if user_context == "طريق عادي":
            final_query += " في المدينة طريق عادي"
        elif user_context == "طريق سيارة":
            final_query += " طريق سيارة أوتوروت"
        
        with st.spinner("⏳ جاري البحث..."):
            result = search.search(final_query, limit=num_results)
            
            if show_analysis and result['query_keywords']:
                st.info(f"🔑 كلمات البحث: {', '.join(result['query_keywords'])}")
        
        if not result['results']:
            st.warning("⚠️ لم يتم العثور على نتائج")
            return
        
        # Show search results
        if show_scores:
            with st.expander("🔍 نتائج البحث"):
                for i, res in enumerate(result['results'], 1):
                    st.markdown(f"**{i}. {res['id']}** - {res['description'][:80]}... (Score: {res['score']:.3f})")
        
        # Step 3: Generate lawyer response
        with st.spinner("⏳ جاري إعداد الاستشارة..."):
            context = format_context(result['results'])
            
            lawyer_prompt = f"""أنت محامي تونسي حقيقي متخصص في قانون المرور.

**السؤال:** {query}
**السياق:** {user_context}

**قاعدة البيانات:**
{context}

**تعليمات:**
1. إذا السياق "طريق عادي" → استخدم traffic_violation (60 دينار فقط)
2. إذا السياق "طريق سيارة" → استخدم felony (سجن + 200-500 دينار)
3. **لا تخلط بينهما أبداً!**

**الإجابة (كمحامي ودود):**

أ. **مرحباً!** اشرح الوضع القانوني
ب. **🚓 ماذا سيفعل الشرطي:**
   - يوقفك ويطلب (رخصة، رمادية، بطاقة تعريف)
   - يحرر محضر (PV)
   - يعطيك وصل خطية
ج. **💸 العقوبة بالتفصيل:** (الخطية بالضبط، سجن؟، سحب رخصة؟)
د. **ماذا بعد ذلك:** (أين الدفع، كم المدة، كيف تسترجع الرخصة)
هـ. **😊 نصائح:** (كن مهذباً، ظروف مخففة محتملة)"""
            
            try:
                response = reasoning_model.generate_content(lawyer_prompt)
                st.markdown("### 💼 الاستشارة القانونية:")
                st.markdown(response.text)
                
                st.markdown("---")
                st.markdown("### 📚 المصادر:")
                for i, res in enumerate(result['results'], 1):
                    with st.expander(f"{i}. {res['id']} - {res['doc_type_ar']}"):
                        st.markdown(f"**الوصف:** {res['description']}")
                        if res['penalty']:
                            st.markdown(f"**العقوبة:** {res['penalty']}")
                
                if st.button("❓ سؤال جديد"):
                    st.session_state.user_context = None
                    st.session_state.query = ""
                    st.rerun()
                
            except Exception as e:
                st.error(f"❌ خطأ: {e}")


if __name__ == "__main__":
    main()
