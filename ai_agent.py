
from ollama import chat
from database import SessionLocal, Task, Note

MODEL = "llama3.2:3b"

SYSTEM_PROMPT = """
Tumhara naam Chiku Verma hai.

Tum ek friendly AI personal assistant ho.
Hindi, Hinglish aur English mein jawab de sakte ho.

Tumhare paas ye tools available hain:

1. create_task: user ke liye task banana.
2. list_tasks: saved tasks dikhana.
3. create_note: title aur content ke saath note save karna.
4. list_notes: saved notes dikhana.

Rules:
- Jab user task banane ko kahe, create_task use karo.
- Jab user tasks dekhne ko kahe, list_tasks use karo.
- Jab user note save karne ko kahe, create_note use karo.
- Jab user notes dekhne ko kahe, list_notes use karo.
- Tool ka result milne ke baad hi success batao.
- Fake information ya fake success mat batana.
- Delete ya destructive actions khud se mat karna.
- Agar request unclear ho, pehle clarification maango.
- Jawab simple aur clear rakho.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_task",
            "description": "Create a new task",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Task title"
                    }
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "Show all saved tasks",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_note",
            "description": "Save a new note",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["title", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_notes",
            "description": "Show all saved notes",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    }
]


def create_task(title):
    db = SessionLocal()
    try:
        task = Task(title=title)
        db.add(task)
        db.commit()
        db.refresh(task)

        return {
            "success": True,
            "message": "Task saved successfully",
            "task_id": task.id,
            "title": task.title
        }
    finally:
        db.close()


def list_tasks():
    db = SessionLocal()
    try:
        tasks = db.query(Task).order_by(Task.id.desc()).all()

        return [
            {
                "id": task.id,
                "title": task.title,
                "completed": task.completed
            }
            for task in tasks
        ]
    finally:
        db.close()


def create_note(title, content):
    db = SessionLocal()
    try:
        note = Note(title=title, content=content)
        db.add(note)
        db.commit()
        db.refresh(note)

        return {
            "success": True,
            "message": "Note saved successfully",
            "note_id": note.id,
            "title": note.title
        }
    finally:
        db.close()


def list_notes():
    db = SessionLocal()
    try:
        notes = db.query(Note).order_by(Note.id.desc()).all()

        return [
            {
                "id": note.id,
                "title": note.title,
                "content": note.content
            }
            for note in notes
        ]
    finally:
        db.close()


AVAILABLE_FUNCTIONS = {
    "create_task": create_task,
    "list_tasks": list_tasks,
    "create_note": create_note,
    "list_notes": list_notes
}


def get_ai_response(message, history=None):

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": message
    })

    response = chat(
        model=MODEL,
        messages=messages,
        tools=TOOLS
    )

    messages.append(response.message)

    # Execute requested tools
    while response.message.tool_calls:

        for tool in response.message.tool_calls:

            function_name = tool.function.name
            arguments = tool.function.arguments

            if function_name not in AVAILABLE_FUNCTIONS:
                result = {"error": "Unknown tool"}
            else:
                try:
                    function = AVAILABLE_FUNCTIONS[function_name]
                    result = function(**arguments)
                except Exception as error:
                    result = {"error": str(error)}

            messages.append({
                "role": "tool",
                "name": function_name,
                "content": str(result)
            })

        response = chat(
            model=MODEL,
            messages=messages,
            tools=TOOLS
        )

        messages.append(response.message)

    return response.message.content
