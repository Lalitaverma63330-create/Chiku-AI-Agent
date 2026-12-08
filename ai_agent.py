
import json
import re

from ollama import chat
from database import SessionLocal, Task, Note

MODEL = "llama3.2:3b"

SYSTEM_PROMPT = """
Tumhara naam Chiku Verma hai.
Tum ek friendly AI personal assistant ho.
Hindi, Hinglish aur English mein jawab de sakte ho.

Tumhare paas 4 tools hain:
1. create_task: naya task save karna.
2. list_tasks: saved tasks dikhana.
3. create_note: note save karna.
4. list_notes: saved notes dikhana.

Rules:
- Task banane par create_task tool use karo.
- Note save karne par create_note tool use karo.
- Tasks ya notes dikhane par relevant list tool use karo.
- Tool ka result milne ke baad hi success batao.
- Raw JSON ko user ko reply mat karna.
- Fake success mat batana.
- Simple aur clear jawab do.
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
                    "title": {"type": "string"}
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


def execute_tool(name, arguments):
    if name not in AVAILABLE_FUNCTIONS:
        return {"success": False, "error": "Unknown tool"}

    try:
        result = AVAILABLE_FUNCTIONS[name](**arguments)
        return result
    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


def extract_json_tool(content):
    if not content:
        return None

    # JSON ko normal text ya code fence se extract karo
    match = re.search(r"\{.*\}", content, re.DOTALL)

    if not match:
        return None

    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None

    if not isinstance(data, dict):
        return None

    name = data.get("name")
    arguments = data.get("parameters", data.get("arguments", {}))

    if name in AVAILABLE_FUNCTIONS and isinstance(arguments, dict):
        return name, arguments

    return None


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

    # Maximum 3 tool-processing rounds
    for _ in range(3):

        tool_calls = response.message.tool_calls or []

        if tool_calls:
            messages.append(response.message)

            for tool in tool_calls:
                name = tool.function.name
                arguments = tool.function.arguments or {}

                result = execute_tool(name, arguments)

                messages.append({
                    "role": "tool",
                    "content": json.dumps(result, ensure_ascii=False)
                })

        else:
            content = response.message.content or ""

            json_tool = extract_json_tool(content)

            if not json_tool:
                return content

            name, arguments = json_tool

            result = execute_tool(name, arguments)

            messages.append({
                "role": "assistant",
                "content": "Tool request received."
            })

            messages.append({
                "role": "tool",
                "content": json.dumps(result, ensure_ascii=False)
            })

        response = chat(
            model=MODEL,
            messages=messages,
            tools=TOOLS
        )

    final_content = response.message.content or ""

    if extract_json_tool(final_content):
        return "Tool process complete nahi ho paya. Please dobara try karo."

    return final_content
