from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime
from .config import settings
from .database import init_db, get_session
from .models import User, Task, TaskWatcher, Comment, Notification
from .schemas import UserOut, TaskIn, TaskOut, CommentIn, CommentOut, NotificationOut
from .deps import get_current_user
from .auth import router as auth_router

app = FastAPI(title=settings.APP_NAME)

from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse
import os


origins = [o.strip() for o in settings.BACKEND_CORS_ORIGINS.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/health")
def health():
    return {"ok": True, "app": settings.APP_NAME}

# -------- Users --------
@app.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user

@app.get("/users", response_model=List[UserOut])
def list_users(session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    users = session.exec(select(User)).all()
    return users

# -------- Tasks --------
@app.post("/tasks", response_model=TaskOut)
def create_task(payload: TaskIn, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    task = Task(
        title=payload.title,
        description=payload.description or "",
        status=payload.status,
        priority=payload.priority,
        due_date=payload.due_date,
        labels=payload.labels or "",
        creator_id=user.id,
        assignee_id=payload.assignee_id
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    # watchers
    if payload.watcher_ids:
        for wid in payload.watcher_ids:
            session.add(TaskWatcher(user_id=wid, task_id=task.id))
        session.commit()

    # notifications
    target_user_ids = set((payload.watcher_ids or []))
    if payload.assignee_id and payload.assignee_id != user.id:
        target_user_ids.add(payload.assignee_id)
        text = f"U caktuat detyrën: {task.title}"
        session.add(Notification(user_id=payload.assignee_id, task_id=task.id, type="task_assigned", text=text))
    for wid in (payload.watcher_ids or []):
        if wid != user.id:
            session.add(Notification(user_id=wid, task_id=task.id, type="info", text=f"Detyrë e re: {task.title}"))
    session.commit()
    return task

@app.get("/tasks", response_model=List[TaskOut])
def list_tasks(
    status: Optional[str] = None, q: Optional[str] = None,
    session: Session = Depends(get_session), user: User = Depends(get_current_user)
):
    stmt = select(Task)
    if status:
        stmt = stmt.where(Task.status == status)
    tasks = session.exec(stmt).all()
    if q:
        tasks = [t for t in tasks if (q.lower() in t.title.lower()) or (q.lower() in (t.description or "").lower())]
    return tasks

@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.put("/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskIn, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    # permissions: any member can update for MVP
    old_status = task.status
    task.title = payload.title
    task.description = payload.description or ""
    task.status = payload.status
    task.priority = payload.priority
    task.due_date = payload.due_date
    task.labels = payload.labels or ""
    task.assignee_id = payload.assignee_id
    task.updated_at = datetime.utcnow()
    # reset watchers
    session.exec(select(TaskWatcher).where(TaskWatcher.task_id == task.id))
    # For simplicity, delete and re-add watchers
    from sqlmodel import delete
    session.exec(delete(TaskWatcher).where(TaskWatcher.task_id == task.id))
    if payload.watcher_ids:
        for wid in payload.watcher_ids:
            session.add(TaskWatcher(user_id=wid, task_id=task.id))
    session.commit()

    # notifications
    if old_status != task.status and task.assignee_id:
        text = f"Statusi u ndryshua në {task.status} për: {task.title}"
        session.add(Notification(user_id=task.assignee_id, task_id=task.id, type="status_changed", text=text))
        session.commit()
    return task

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    from sqlmodel import delete
    session.exec(delete(TaskWatcher).where(TaskWatcher.task_id == task.id))
    session.exec(delete(Comment).where(Comment.task_id == task.id))
    session.exec(delete(Notification).where(Notification.task_id == task.id))
    session.delete(task)
    session.commit()
    return {"ok": True}

# -------- Comments --------
@app.get("/tasks/{task_id}/comments", response_model=List[CommentOut])
def list_comments(task_id: int, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    comments = session.exec(select(Comment).where(Comment.task_id == task_id).order_by(Comment.created_at)).all()
    return comments

@app.post("/tasks/{task_id}/comments", response_model=CommentOut)
def add_comment(task_id: int, payload: CommentIn, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    comment = Comment(task_id=task_id, author_id=user.id, content=payload.content)
    session.add(comment)
    session.commit()
    session.refresh(comment)
    # notify
    if task.assignee_id and task.assignee_id != user.id:
        session.add(Notification(user_id=task.assignee_id, task_id=task.id, type="comment", text=f"Koment i ri te '{task.title}'"))
    # watchers
    watchers = session.exec(select(TaskWatcher).where(TaskWatcher.task_id == task.id)).all()
    for w in watchers:
        if w.user_id != user.id:
            session.add(Notification(user_id=w.user_id, task_id=task.id, type="comment", text=f"Koment i ri te '{task.title}'"))
    session.commit()
    return comment

# -------- Notifications --------
@app.get("/notifications", response_model=List[NotificationOut])
def list_notifications(session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    notifs = session.exec(select(Notification).where(Notification.user_id == user.id).order_by(Notification.created_at.desc())).all()
    return notifs

@app.post("/notifications/{notif_id}/read")
def mark_notification_read(notif_id: int, session: Session = Depends(get_session), user: User = Depends(get_current_user)):
    notif = session.get(Notification, notif_id)
    if not notif or notif.user_id != user.id:
        raise HTTPException(status_code=404, detail="Notification not found")
    notif.read = True
    session.commit()
    return {"ok": True}

# ---- Static frontend (SPA) ----
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
if not os.path.isdir(STATIC_DIR):
    os.makedirs(STATIC_DIR, exist_ok=True)

# Serve index.html for SPA routes
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")


@app.get("/debug/health_oauth")
def health_oauth():
    # Does NOT expose secrets
    return {
        "ok": True,
        "app": settings.APP_NAME,
        "frontend_url": settings.FRONTEND_URL,
        "oauth_redirect_uri": settings.OAUTH_REDIRECT_URI
    }
