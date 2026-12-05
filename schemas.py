from pydantic import BaseModel, ConfigDict
from datetime import datetime

class TaskCreate(BaseModel):
    title: str
    description: str | None=None

class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None=None
    is_completed: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class TaskUpdate(BaseModel):
    title: str | None=None
    description: str | None=None
    is_completed: bool | None=None

class UserCreate(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str

class Token(BaseModel):
    access_token: str
    token_type: str
