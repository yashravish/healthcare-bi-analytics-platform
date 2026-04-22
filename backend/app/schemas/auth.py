"""Auth request and response schemas."""

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    email: EmailStr
    full_name: str


class CurrentUser(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
