"""
FastAPI Main Application
Traffic Quiz API with Gemini AI Integration
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings

# Initialize FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API for Traffic Quiz App with AI-powered question generation",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Traffic Quiz API",
        "version": "1.0.0",
        "docs": "/api/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "api": "running",
        "database": "connected"  # TODO: Add actual DB check
    }


@app.get("/api/categories")
async def get_categories():
    """Get all available quiz categories"""
    return {
        "categories": settings.CATEGORIES
    }


# Import and include routers
# Using Supabase Auth and mock quiz (works without Gemini API)
from routers import auth_supabase
from routers import quiz_mock as quiz
from routers import progress_simple as progress

app.include_router(auth_supabase.router, prefix=f"{settings.API_V1_PREFIX}/auth", tags=["Authentication"])
app.include_router(quiz.router, prefix=f"{settings.API_V1_PREFIX}/quiz", tags=["Quiz"])
app.include_router(progress.router, prefix=f"{settings.API_V1_PREFIX}/progress", tags=["Progress"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
