from fastapi import HTTPException, Response, Request

from src.cache.cache_service import cache_user_set, cache_user_get
from src.core.jwt import create_jwt_token, decode_jwt_token, decode_jwt_token_for_another_requests
from src.core.security import hash_password, verify_password
from src.db.database import get_session
from src.user.models import User
from src.user.schemas import UserCreate, UserLogin, UserOutCreate


async def create_user(user: UserCreate, response: Response):
    try:
        async with get_session() as session:
            hashed_password = await hash_password(
                user.password
            )
            user_db = User(
                username=user.username,
                hashed_password=hashed_password,
                email=str(user.email),
            )
            session.add(user_db)
            cache_data = {"hashed_password": hashed_password}
            await cache_user_set(
                user_db.username,
                cache_data
            )
            create_jwt_token(response, user_db.username)
            return UserOutCreate(
                username=user_db.username,
                email=user.email,
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def login_user(user: UserLogin, response: Response):
    try:
        async with get_session() as session:
            cached = await cache_user_get(user.username)
            if cached:
                hashed_password = cached["hashed_password"]
                if await verify_password(user.password, hashed_password):
                    create_jwt_token(response, user.username)
                    return {"message": "Login successful"}
                raise HTTPException(status_code=401, detail="Invalid credentials")

            user_db = await session.get(User, user.username)
            if not user_db:
                raise HTTPException(status_code=404, detail="User not found")
            if await verify_password(user.password, user_db.hashed_password):
                create_jwt_token(response, user.username)
                cache_data = {"hashed_password": user_db.hashed_password}
                await cache_user_set(user.username, cache_data)
                return {"message": "Login successful"}
            raise HTTPException(status_code=401, detail="Invalid credentials")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))