from pydantic import BaseModel, Field, EmailStr


class UserBase(BaseModel):
    username: str = Field(min_length=3, pattern='^[a-zA-Z0-9_]+$')

class UserCreate(UserBase):
    password: str = Field(min_length=8)
    email: EmailStr

class UserLogin(UserBase):
    password: str = Field(min_length=8)

class UserOutCreate(UserBase):
    email: EmailStr