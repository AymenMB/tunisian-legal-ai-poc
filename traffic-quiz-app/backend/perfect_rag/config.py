"""
Perfect RAG Configuration
Gemini + Qdrant with hybrid search
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Qdrant Configuration (NEW CLUSTER)
QDRANT_URL = "https://b8b7dfbb-1ccd-48a0-994b-28833a54142e.eu-west-1-0.aws.cloud.qdrant.io:6333"
QDRANT_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.u-OjsMCB-8YrnHATnwFYPD5ihxFyDFxUqIIa-dX7b8A"
COLLECTION_NAME = "tunisia_traffic_law"

# Gemini Configuration
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY")  # Using GOOGLE_API_KEY from .env
EMBEDDING_MODEL = "models/text-embedding-004"
CHAT_MODEL = "gemini-flash-latest"
REASONING_MODEL = "gemini-flash-latest"  # gemini-2.5-pro
EMBEDDING_DIMENSION = 768

# Data Files Configuration
DATA_DIR = "المخالفات RAG"
FILES_CONFIG = {
    "felonies": {
        "path": "الجنح_والجنايات_المرورية_للRAG.md",
        "type": "felony",
        "type_ar": "جنحة أو جناية",
        "header_id": "violation-",
        "description": "الجنح والجنايات المرورية - جرائم خطيرة مع عقوبات سجنية"
    },
    "traffic_violations": {
        "path": "المخالفات_المرورية_للRAG.md",
        "type": "traffic_violation",
        "type_ar": "مخالفة مرورية",
        "header_id": "traffic-violation-",
        "description": "المخالفات المرورية البسيطة - خطايا مالية فقط"
    },
    "license_suspension": {
        "path": "حالات_سحب_رخصة_السياقة_للRAG.md",
        "type": "license_suspension",
        "type_ar": "حالة سحب رخصة",
        "header_id": "license-suspension-",
        "description": "حالات سحب رخصة السياقة وإجراءاتها"
    },
    "road_property_crimes": {
        "path": "جرائم_الإعتداء_على_الملك_العام_للطرقات_للRAG.md",
        "type": "road_property_crime",
        "type_ar": "جريمة اعتداء على الملك العام",
        "header_id": "road-property-",
        "description": "جرائم الإعتداء على الملك العام للطرقات"
    }
}

# Search Configuration
SEARCH_LIMIT = 5
HYBRID_ALPHA = 0.5  # 0.5 = equal weight for semantic and keyword search

# Validate
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file!")
