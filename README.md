# Chiku Verma AI Agent 🤖

**Chiku Verma AI Agent** is a personal AI assistant built using Python, FastAPI, Ollama, and SQLite.

It can chat with users, create and manage tasks, save notes, and maintain chat history.

## 🚀 Features

- AI-powered chat assistant
- Natural language tool calling
- Create and view tasks
- Create and view notes
- SQLite database integration
- Chat history storage
- REST API using FastAPI
- Automated testing using Pytest
- Dark-themed web interface

## 🛠️ Technologies Used

- Python 3.13
- FastAPI
- Ollama
- Llama 3.2 (3B)
- SQLite
- SQLAlchemy
- HTML
- CSS
- JavaScript
- Pytest

## 📁 Project Structure

```text
Chiku-AI-Agent/
│
├── app.py
├── ai_agent.py
├── database.py
├── requirements.txt
├── README.md
│
├── database/
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
├── test/
│   └── test_app.py
│
└── venv/
```

## ⚙️ Installation

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Open the project folder:

```bash
cd Chiku-AI-Agent
```

3. Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Install Ollama and download the model:

```bash
ollama pull llama3.2:3b
```

6. Start the application:

```bash
uvicorn app:app --reload
```

7. Open in your browser:

```text
http://127.0.0.1:8000
```

Make sure Ollama is running before using the AI chat features.

## 🧪 Run Tests

Run automated tests using:

```bash
pytest -v
```

**Current test result:** 5 tests passed.

## 👩‍💻 Developer

**Lalita Verma**

Python | AI Development | FastAPI | Machine Learning

---

*Chiku Verma AI Agent — A learning project focused on building practical AI applications.*