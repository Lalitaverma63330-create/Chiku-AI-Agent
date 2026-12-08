
from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from pathlib import Path

from database import (
    Base,
    engine,
    get_db,
    Task,
    Note,
    ChatMessage
)

from ai_agent import get_ai_response


BASE_DIR = Path(__file__).resolve().parent

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Chiku Verma AI Agent",
    version="2.0.0",
    description="A personal AI assistant powered by FastAPI and Ollama"
)

app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)


# REQUEST MODELS

class ChatRequest(BaseModel):
    message: str


class TaskRequest(BaseModel):
    title: str


class NoteRequest(BaseModel):
    title: str
    content: str


# HOME PAGE

@app.get("/")
def home():
    return FileResponse(BASE_DIR / "templates" / "index.html")


# HEALTH CHECK

@app.get("/health")
def health():
    return {
        "status": "online",
        "assistant": "Chiku Verma",
        "version": "2.0.0"
    }


# CHAT API

@app.post("/chat")
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    history = db.query(ChatMessage).order_by(
        ChatMessage.id.desc()
    ).limit(10).all()

    history = [
        {"role": item.role, "content": item.content}
        for item in reversed(history)
    ]

    try:
        reply = get_ai_response(message, history)
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI service is unavailable. Please check Ollama."
        )

    db.add(ChatMessage(role="user", content=message))
    db.add(ChatMessage(role="assistant", content=reply))
    db.commit()

    return {"reply": reply}


# TASK APIs

@app.get("/tasks")
def get_tasks(db: Session = Depends(get_db)):
    return db.query(Task).order_by(Task.id.desc()).all()


@app.post("/tasks")
def create_task(
    request: TaskRequest,
    db: Session = Depends(get_db)
):
    title = request.title.strip()

    if not title:
        raise HTTPException(status_code=400, detail="Task title is required")

    task = Task(title=title)
    db.add(task)
    db.commit()
    db.refresh(task)

    return task


@app.patch("/tasks/{task_id}")
def complete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.completed = not task.completed
    db.commit()
    db.refresh(task)

    return task


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()

    return {"message": "Task deleted successfully"}


# NOTE APIs

@app.get("/notes")
def get_notes(db: Session = Depends(get_db)):
    return db.query(Note).order_by(Note.id.desc()).all()


@app.post("/notes")
def create_note(
    request: NoteRequest,
    db: Session = Depends(get_db)
):
    title = request.title.strip()
    content = request.content.strip()

    if not title or not content:
        raise HTTPException(
            status_code=400,
            detail="Note title and content are required"
        )

    note = Note(title=title, content=content)
    db.add(note)
    db.commit()
    db.refresh(note)

    return note


@app.put("/notes/{note_id}")
def update_note(
    note_id: int,
    request: NoteRequest,
    db: Session = Depends(get_db)
):
    note = db.query(Note).filter(Note.id == note_id).first()

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    if not request.title.strip() or not request.content.strip():
        raise HTTPException(
            status_code=400,
            detail="Note title and content are required"
        )

    note.title = request.title.strip()
    note.content = request.content.strip()

    db.commit()
    db.refresh(note)

    return note


@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    db.delete(note)
    db.commit()

    return {"message": "Note deleted successfully"}


# CHAT HISTORY

@app.get("/history")
def get_history(db: Session = Depends(get_db)):
    messages = db.query(ChatMessage).order_by(
        ChatMessage.id.asc()
    ).all()

    return messages
