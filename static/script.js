
// CHIKU VERMA AI AGENT - VERSION 2.0

const API = "";

// SECTION NAVIGATION

function showSection(section, button) {
    document.querySelectorAll(".content-section").forEach(item => {
        item.classList.remove("active");
    });

    document.getElementById(section + "-section").classList.add("active");

    document.querySelectorAll(".menu-btn").forEach(item => {
        item.classList.remove("active");
    });

    if (button) {
        button.classList.add("active");
    }

    const titles = {
        chat: "Chat",
        tasks: "My Tasks",
        notes: "My Notes",
        history: "Chat History"
    };

    document.getElementById("page-title").textContent = titles[section];

    if (section === "tasks") loadTasks();
    if (section === "notes") loadNotes();
    if (section === "history") loadHistory();
}


// CHAT FUNCTIONS

const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const chatMessages = document.getElementById("chat-messages");
const welcomeArea = document.getElementById("welcome-area");
const sendButton = document.getElementById("send-btn");


function addMessage(text, sender) {
    welcomeArea.style.display = "none";

    const message = document.createElement("div");
    message.className = "message " + sender;
    message.textContent = text;

    chatMessages.appendChild(message);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


async function sendMessage(message) {
    message = message.trim();

    if (!message) return;

    addMessage(message, "user");

    messageInput.value = "";
    sendButton.disabled = true;
    sendButton.textContent = "...";

    const loading = document.createElement("div");
    loading.className = "message bot";
    loading.textContent = "Chiku is thinking...";
    chatMessages.appendChild(loading);

    try {
        const response = await fetch(API + "/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        loading.remove();

        if (!response.ok) {
            throw new Error(data.detail || "Chat request failed");
        }

        addMessage(data.reply, "bot");

    } catch (error) {
        loading.remove();
        addMessage("Error: " + error.message, "bot");
    }

    sendButton.disabled = false;
    sendButton.textContent = "➤";
    messageInput.focus();
}


chatForm.addEventListener("submit", function(event) {
    event.preventDefault();
    sendMessage(messageInput.value);
});


function sendSuggestion(message) {
    sendMessage(message);
}


function newChat() {
    chatMessages.innerHTML = "";
    welcomeArea.style.display = "block";
    messageInput.value = "";

    const chatButton = document.querySelector(
        '.menu-btn[onclick*="chat"]'
    );

    showSection("chat", chatButton);
}


// TASK FUNCTIONS

const taskForm = document.getElementById("task-form");
const taskList = document.getElementById("task-list");


async function loadTasks() {
    try {
        const response = await fetch(API + "/tasks");

        if (!response.ok) {
            throw new Error("Could not load tasks");
        }

        const tasks = await response.json();

        taskList.innerHTML = "";

        if (tasks.length === 0) {
            taskList.textContent = "No tasks available.";
            taskList.className = "data-list empty-message";
            return;
        }

        taskList.className = "data-list";

        tasks.forEach(task => {
            const card = document.createElement("div");
            card.className = "data-card";

            const title = document.createElement("h3");
            title.textContent = task.title;

            const status = document.createElement("p");
            status.textContent = task.completed
                ? "Status: Completed"
                : "Status: Pending";

            const completeButton = document.createElement("button");
            completeButton.textContent = task.completed
                ? "Mark Pending"
                : "Complete";

            completeButton.addEventListener("click", () => {
                updateTask(task.id);
            });

            const deleteButton = document.createElement("button");
            deleteButton.textContent = "Delete";

            deleteButton.addEventListener("click", () => {
                deleteTask(task.id);
            });

            card.append(title, status, completeButton, deleteButton);
            taskList.appendChild(card);
        });

    } catch (error) {
        taskList.textContent = error.message;
    }
}


taskForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const title = document.getElementById("task-title").value.trim();

    if (!title) return;

    try {
        const response = await fetch(API + "/tasks", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ title: title })
        });

        if (!response.ok) {
            throw new Error("Could not save task");
        }

        taskForm.reset();
        loadTasks();

    } catch (error) {
        alert(error.message);
    }
});


async function updateTask(id) {
    try {
        const response = await fetch(API + "/tasks/" + id, {
            method: "PATCH"
        });

        if (!response.ok) {
            throw new Error("Could not update task");
        }

        loadTasks();

    } catch (error) {
        alert(error.message);
    }
}


async function deleteTask(id) {
    if (!confirm("Are you sure you want to delete this task?")) return;

    try {
        const response = await fetch(API + "/tasks/" + id, {
            method: "DELETE"
        });

        if (!response.ok) {
            throw new Error("Could not delete task");
        }

        loadTasks();

    } catch (error) {
        alert(error.message);
    }
}


// NOTES FUNCTIONS

const noteForm = document.getElementById("note-form");
const noteList = document.getElementById("note-list");


async function loadNotes() {
    try {
        const response = await fetch(API + "/notes");

        if (!response.ok) {
            throw new Error("Could not load notes");
        }

        const notes = await response.json();

        noteList.innerHTML = "";

        if (notes.length === 0) {
            noteList.textContent = "No notes available.";
            noteList.className = "data-list empty-message";
            return;
        }

        noteList.className = "data-list";

        notes.forEach(note => {
            const card = document.createElement("div");
            card.className = "data-card";

            const title = document.createElement("h3");
            title.textContent = note.title;

            const content = document.createElement("p");
            content.textContent = note.content;

            const deleteButton = document.createElement("button");
            deleteButton.textContent = "Delete";

            deleteButton.addEventListener("click", () => {
                deleteNote(note.id);
            });

            card.append(title, content, deleteButton);
            noteList.appendChild(card);
        });

    } catch (error) {
        noteList.textContent = error.message;
    }
}


noteForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const title = document.getElementById("note-title").value.trim();
    const content = document.getElementById("note-content").value.trim();

    if (!title || !content) return;

    try {
        const response = await fetch(API + "/notes", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                title: title,
                content: content
            })
        });

        if (!response.ok) {
            throw new Error("Could not save note");
        }

        noteForm.reset();
        loadNotes();

    } catch (error) {
        alert(error.message);
    }
});


async function deleteNote(id) {
    if (!confirm("Are you sure you want to delete this note?")) return;

    try {
        const response = await fetch(API + "/notes/" + id, {
            method: "DELETE"
        });

        if (!response.ok) {
            throw new Error("Could not delete note");
        }

        loadNotes();

    } catch (error) {
        alert(error.message);
    }
}


// CHAT HISTORY

const historyList = document.getElementById("history-list");


async function loadHistory() {
    try {
        const response = await fetch(API + "/history");

        if (!response.ok) {
            throw new Error("Could not load chat history");
        }

        const messages = await response.json();

        historyList.innerHTML = "";

        if (messages.length === 0) {
            historyList.textContent = "No chat history available.";
            return;
        }

        messages.forEach(item => {
            const card = document.createElement("div");
            card.className = "data-card";

            const heading = document.createElement("h3");
            heading.textContent = item.role === "user"
                ? "You"
                : "Chiku Verma";

            const content = document.createElement("p");
            content.textContent = item.content;

            card.append(heading, content);
            historyList.appendChild(card);
        });

    } catch (error) {
        historyList.textContent = error.message;
    }
}
