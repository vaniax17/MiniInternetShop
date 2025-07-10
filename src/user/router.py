from fastapi import APIRouter, Response
from pydantic import EmailStr

from src.user.crud import create_user, login_user
from src.user.schemas import UserCreate, UserOutCreate, UserLogin

router = APIRouter()

@router.post("/signup")
async def signup_endpoint(username: str, password: str, email: EmailStr, response: Response):
    try:
        user_data = UserCreate(username=username, password=password, email=email)
        return await create_user(user_data, response=response)
    except Exception as e:
        return {"error": str(e)}

@router.get("/login")
async def login_endpoint(username: str, password: str, response: Response):
    try:
        user_data = UserLogin(username=username, password=password)
        return await login_user(user_data, response=response)
    except Exception as e:
        return {"error": str(e)}