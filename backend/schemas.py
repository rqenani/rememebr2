from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

class UserOut(BaseModel):
    id: int
    email: str
    name: str
    avatar: Optional[str] = None
    plan: str

    class Config:
        from_attributes = True

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TaskIn(BaseModel):
    title: str
    description: Optional[str] = ""
    status: str = "open"
    priority: str = "normal"
    due_date: Optional[datetime] = None
    labels: Optional[str] = ""
    assignee_id: Optional[int] = None
    watcher_ids: Optional[List[int]] = []

class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = ""
    status: str
    priority: str
    due_date: Optional[datetime] = None
    labels: Optional[str] = ""
    creator_id: int
    assignee_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class CommentIn(BaseModel):
    content: str

class CommentOut(BaseModel):
    id: int
    task_id: int
    author_id: int
    content: str
    created_at: datetime

    class Config:
        from_attributes = True

class NotificationOut(BaseModel):
    id: int
    user_id: int
    task_id: Optional[int] = None
    type: str
    text: str
    created_at: datetime
    read: bool

    class Config:
        from_attributes = True


class RegisterIn(BaseModel):
    name: str
    email: str
    password: str

class LoginIn(BaseModel):
    email: str
    password: str
