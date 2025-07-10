import asyncio

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()

async def hash_password(password: str) -> str:
    return await asyncio.to_thread(ph.hash, password)

async def verify_password(password: str, hashed_password: str) -> bool:
    try:
        return await asyncio.to_thread(ph.verify, hashed_password, password)
    except VerifyMismatchError:
        return False