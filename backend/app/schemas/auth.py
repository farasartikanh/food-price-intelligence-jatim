"""Schema Pydantic untuk autentikasi."""
from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class UserInfo(BaseModel):
    id: int
    username: str
    email: str
    role: str
    user_type: str

    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserInfo


class TokenData(BaseModel):
    user_id: int
    username: str
    role: str
    user_type: str
