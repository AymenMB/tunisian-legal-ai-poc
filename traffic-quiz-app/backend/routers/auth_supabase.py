"""
Alternative authentication using Supabase Auth directly
This bypasses SQLAlchemy and psycopg2 encoding issues
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from supabase import create_client, Client
from config import settings
import jwt
from datetime import datetime, timedelta

router = APIRouter(tags=["auth-supabase"])

# Supabase client
supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)


class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    username: str
    level: int = 1
    total_xp: int = 0


@router.post("/register", response_model=dict)
async def register(user_data: UserRegister):
    """Register a new user using Supabase Auth"""
    try:
        # Sign up with Supabase Auth
        auth_response = supabase.auth.sign_up({
            "email": user_data.email,
            "password": user_data.password,
            "options": {
                "data": {
                    "username": user_data.username,
                    "level": 1,
                    "total_xp": 0
                }
            }
        })
        
        if auth_response.user is None:
            raise HTTPException(status_code=400, detail="فشل إنشاء الحساب")
        
        # Create JWT token
        access_token = create_access_token(data={"sub": auth_response.user.email})
        
        # Return user data
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": str(auth_response.user.id),
                "email": auth_response.user.email,
                "username": user_data.username,
                "level": 1,
                "total_xp": 0
            }
        }
    
    except Exception as e:
        if "already registered" in str(e).lower() or "already exists" in str(e).lower():
            raise HTTPException(status_code=400, detail="البريد الإلكتروني مسجل بالفعل")
        raise HTTPException(status_code=500, detail=f"حدث خطأ: {str(e)}")


@router.post("/login", response_model=dict)
async def login(user_data: UserLogin):
    """Login user using Supabase Auth"""
    try:
        # Sign in with Supabase Auth
        auth_response = supabase.auth.sign_in_with_password({
            "email": user_data.email,
            "password": user_data.password
        })
        
        if auth_response.user is None:
            raise HTTPException(status_code=401, detail="البريد الإلكتروني أو كلمة المرور غير صحيحة")
        
        # Create JWT token
        access_token = create_access_token(data={"sub": auth_response.user.email})
        
        # Get user metadata
        user_metadata = auth_response.user.user_metadata or {}
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": str(auth_response.user.id),
                "email": auth_response.user.email,
                "username": user_metadata.get("username", user_data.email.split("@")[0]),
                "level": user_metadata.get("level", 1),
                "total_xp": user_metadata.get("total_xp", 0)
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        if "invalid" in str(e).lower() or "credentials" in str(e).lower():
            raise HTTPException(status_code=401, detail="البريد الإلكتروني أو كلمة المرور غير صحيحة")
        raise HTTPException(status_code=500, detail=f"حدث خطأ: {str(e)}")


def create_access_token(data: dict):
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt
