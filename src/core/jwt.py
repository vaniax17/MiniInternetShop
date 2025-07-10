from datetime import timedelta

from authx import AuthX, AuthXConfig
from fastapi import Request, Response

from src.core.config import settings

config = AuthXConfig(
    JWT_ALGORITHM=settings.algorithm,
    JWT_SECRET_KEY=settings.secret_key,
    JWT_TOKEN_LOCATION=["cookies"],
    JWT_ACCESS_COOKIE_NAME="access_token",
    JWT_REFRESH_COOKIE_NAME="refresh_token",
    JWT_COOKIE_SAMESITE="lax",
    JWT_COOKIE_DOMAIN="localhost",
    JWT_ACCESS_TOKEN_EXPIRES=timedelta(minutes=60),
    JWT_REFRESH_TOKEN_EXPIRES=timedelta(days=7),
    JWT_COOKIE_CSRF_PROTECT=False,
)

authx = AuthX(config=config)

def create_jwt_token(response: Response, username: str) -> None:
    access_token = authx.create_access_token(uid=username)
    refresh_token = authx.create_refresh_token(uid=username)
    authx.set_access_cookies(access_token, response=response)
    authx.set_refresh_cookies(refresh_token, response=response)

async def decode_jwt_token(request: Request) -> str:
    token = await authx.get_access_token_from_request(request)
    payload = authx.verify_token(token, verify_csrf=False)
    return payload.sub

async def decode_jwt_token_for_another_requests(request: Request) -> str:
    token = await authx.get_refresh_token_from_request(request)
    payload = authx.verify_token(token)
    return payload.sub
