
from pydantic import BaseModel
from typing import Literal

class UserCreate(BaseModel):
    email: str
    password: str
    role: Literal['user', 'recruiter']

class UserInDB(BaseModel):
    id: int
    email: str
    role: str

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
