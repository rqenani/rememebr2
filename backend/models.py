from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    name: str
    avatar: Optional[str] = None
    plan: str = "free"  # free, pro, team
    password_hash: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    tasks_assigned: List["Task"] = Relationship(back_populates="assignee")
    comments: List["Comment"] = Relationship(back_populates="author")

class TaskWatcher(SQLModel, table=True):
    user_id: int = Field(primary_key=True)
    task_id: int = Field(primary_key=True)

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = ""
    status: str = "open"  # open, in_progress, blocked, done
    priority: str = "normal"  # low, normal, high, urgent
    due_date: Optional[datetime] = None
    labels: Optional[str] = ""  # comma separated
    creator_id: int
    assignee_id: Optional[int] = Field(default=None, foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    assignee: Optional[User] = Relationship(back_populates="tasks_assigned")
    watchers: List[TaskWatcher] = Relationship()

class Comment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="task.id")
    author_id: int = Field(foreign_key="user.id")
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    author: User = Relationship(back_populates="comments")

class Notification(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(index=True)
    task_id: Optional[int] = None
    type: str = "info"  # task_assigned, comment, status_changed, info
    text: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    read: bool = False
