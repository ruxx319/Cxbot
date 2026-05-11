"""
CXBot - Customer Support Bot Backend
A simple FastAPI backend for managing support bots and knowledge bases.
"""

from fastapi import FastAPI, HTTPException
import os
import uuid
import requests

app = FastAPI(title="CXBot API")

# Directories
DATA_DIR = "data"
SESSIONS_DIR = "sessions"

# Ensure directories exist
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
if not os.path.exists(SESSIONS_DIR):
    os.makedirs(SESSIONS_DIR)

# OpenRouter API configuration
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def read_env():
    """Read env.txt file and return as dict."""
    env = {}
    try:
        file = open("env.txt", "r")
        lines = file.readlines()
        file.close()
        for line in lines:
            line = line.strip()
            if line and "=" in line and not line.startswith("#"):
                parts = line.split("=", 1)
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip()
                    # Remove quotes if present
                    if value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    elif value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    env[key] = value
    except:
        pass
    return env


OPENROUTER_API_KEY = read_env().get("OPENROUTER_API_KEY", "")


def read_config():
    """Read config.txt and return as dict."""
    config = {}
    try:
        file = open("config.txt", "r")
        lines = file.readlines()
        file.close()
        for line in lines:
            line = line.strip()
            if line and "=" in line:
                parts = line.split("=")
                if len(parts) == 2:
                    config[parts[0]] = parts[1]
    except:
        pass
    return config


def read_bots():
    """Read bots.txt and return list of bot dicts."""
    bots = []
    filepath = DATA_DIR + "/bots.txt"
    try:
        file = open(filepath, "r")
        lines = file.readlines()
        file.close()
        for line in lines:
            line = line.strip()
            if line and "|" in line:
                parts = line.split("|")
                if len(parts) == 3:
                    bot = {
                        "id": parts[0],
                        "name": parts[1],
                        "description": parts[2]
                    }
                    bots.append(bot)
    except:
        pass
    return bots


def write_bots(bots):
    """Write list of bot dicts to bots.txt."""
    filepath = DATA_DIR + "/bots.txt"
    file = open(filepath, "w")
    for bot in bots:
        line = bot["id"] + "|" + bot["name"] + "|" + bot["description"] + "\n"
        file.write(line)
    file.close()


def read_kb(bot_id):
    """Read KB entries for a specific bot."""
    entries = []
    filepath = DATA_DIR + "/kb_" + bot_id + ".txt"
    try:
        file = open(filepath, "r")
        lines = file.readlines()
        file.close()
        for line in lines:
            line = line.strip()
            if line and "|" in line:
                parts = line.split("|")
                if len(parts) == 3:
                    entry = {
                        "id": parts[0],
                        "question": parts[1],
                        "answer": parts[2]
                    }
                    entries.append(entry)
    except:
        pass
    return entries


def write_kb(bot_id, entries):
    """Write KB entries for a specific bot."""
    filepath = DATA_DIR + "/kb_" + bot_id + ".txt"
    file = open(filepath, "w")
    for entry in entries:
        line = entry["id"] + "|" + entry["question"] + "|" + entry["answer"] + "\n"
        file.write(line)
    file.close()


def read_session(session_id):
    """Read conversation history for a session."""
    messages = []
    filepath = SESSIONS_DIR + "/" + session_id + ".txt"
    try:
        file = open(filepath, "r")
        lines = file.readlines()
        file.close()
        for line in lines:
            line = line.strip()
            if line and "|" in line:
                parts = line.split("|", 1)  # Split only on first |
                if len(parts) == 2:
                    msg = {
                        "role": parts[0],
                        "content": parts[1]
                    }
                    messages.append(msg)
    except:
        pass
    return messages


def write_session(session_id, messages):
    """Write conversation history for a session."""
    filepath = SESSIONS_DIR + "/" + session_id + ".txt"
    file = open(filepath, "w")
    for msg in messages:
        # Replace newlines in content to preserve format
        content = msg["content"].replace("\n", "\\n")
        line = msg["role"] + "|" + content + "\n"
        file.write(line)
    file.close()


def generate_id():
    """Generate a simple unique ID."""
    return str(uuid.uuid4())[:8]


def call_llm(system_prompt, messages):
    """Call OpenRouter API and return response."""
    if not OPENROUTER_API_KEY:
        return "Error: OPENROUTER_API_KEY not set. Please set the environment variable."

    headers = {
        "Authorization": "Bearer " + OPENROUTER_API_KEY,
        "Content-Type": "application/json"
    }

    # Build messages for API
    api_messages = [{"role": "system", "content": system_prompt}]
    for msg in messages:
        api_messages.append({"role": msg["role"], "content": msg["content"]})

    data = {
        "model": "openai/gpt-oss-20b:free",
        "messages": api_messages
    }
    # print("data:", data)
    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=data)
        result = response.json()
        # print("response:", result)
        if "choices" in result and len(result["choices"]) > 0:
            return result["choices"][0]["message"]["content"]
        elif "error" in result:
            return "Error: " + str(result["error"])
        else:
            return "Error: Unexpected response from LLM"
    except Exception as e:
        return "Error: " + str(e)


# ============== AUTH ENDPOINTS ==============

@app.post("/admin/auth")
def admin_auth(pin: str):
    """Verify admin PIN."""
    config = read_config()
    if config.get("admin_pin") == pin:
        return {"success": True, "message": "Authentication successful"}
    else:
        raise HTTPException(status_code=401, detail="Invalid PIN")


# ============== BOT ENDPOINTS (Entity 1) ==============

@app.post("/admin/bots")
def create_bot(name: str, description: str):
    """Create a new bot."""
    bots = read_bots()
    new_bot = {
        "id": generate_id(),
        "name": name,
        "description": description
    }
    bots.append(new_bot)
    write_bots(bots)
    return {"success": True, "bot": new_bot}


@app.get("/admin/bots")
def list_bots():
    """List all bots."""
    bots = read_bots()
    return {"bots": bots}


@app.put("/admin/bots/{bot_id}")
def update_bot(bot_id: str, name: str = None, description: str = None):
    """Update a bot."""
    bots = read_bots()
    found = False
    for bot in bots:
        if bot["id"] == bot_id:
            if name:
                bot["name"] = name
            if description:
                bot["description"] = description
            found = True
            break
    if not found:
        raise HTTPException(status_code=404, detail="Bot not found")
    write_bots(bots)
    return {"success": True, "message": "Bot updated"}


@app.delete("/admin/bots/{bot_id}")
def delete_bot(bot_id: str):
    """Delete a bot and its KB."""
    bots = read_bots()
    new_bots = []
    found = False
    for bot in bots:
        if bot["id"] == bot_id:
            found = True
        else:
            new_bots.append(bot)
    if not found:
        raise HTTPException(status_code=404, detail="Bot not found")
    write_bots(new_bots)
    # Delete KB file if exists
    kb_file = DATA_DIR + "/kb_" + bot_id + ".txt"
    if os.path.exists(kb_file):
        os.remove(kb_file)
    return {"success": True, "message": "Bot deleted"}


# ============== KB ENDPOINTS (Entity 2) ==============

@app.post("/admin/bots/{bot_id}/kb")
def create_kb_entry(bot_id: str, question: str, answer: str):
    """Add a KB entry to a bot."""
    # Verify bot exists
    bots = read_bots()
    found = False
    for bot in bots:
        if bot["id"] == bot_id:
            found = True
            break
    if not found:
        raise HTTPException(status_code=404, detail="Bot not found")

    entries = read_kb(bot_id)
    new_entry = {
        "id": generate_id(),
        "question": question,
        "answer": answer
    }
    entries.append(new_entry)
    write_kb(bot_id, entries)
    return {"success": True, "entry": new_entry}


@app.get("/admin/bots/{bot_id}/kb")
def list_kb_entries(bot_id: str):
    """List all KB entries for a bot."""
    entries = read_kb(bot_id)
    return {"entries": entries}


@app.put("/admin/bots/{bot_id}/kb/{entry_id}")
def update_kb_entry(bot_id: str, entry_id: str, question: str = None, answer: str = None):
    """Update a KB entry."""
    entries = read_kb(bot_id)
    found = False
    for entry in entries:
        if entry["id"] == entry_id:
            if question:
                entry["question"] = question
            if answer:
                entry["answer"] = answer
            found = True
            break
    if not found:
        raise HTTPException(status_code=404, detail="KB entry not found")
    write_kb(bot_id, entries)
    return {"success": True, "message": "KB entry updated"}


@app.delete("/admin/bots/{bot_id}/kb/{entry_id}")
def delete_kb_entry(bot_id: str, entry_id: str):
    """Delete a KB entry."""
    entries = read_kb(bot_id)
    new_entries = []
    found = False
    for entry in entries:
        if entry["id"] == entry_id:
            found = True
        else:
            new_entries.append(entry)
    if not found:
        raise HTTPException(status_code=404, detail="KB entry not found")
    write_kb(bot_id, new_entries)
    return {"success": True, "message": "KB entry deleted"}


# ============== CHAT ENDPOINTS ==============

@app.post("/chat/{bot_id}")
def chat(bot_id: str, message: str, session_id: str = None):
    """Chat with a bot."""
    # Verify bot exists
    bots = read_bots()
    bot_info = None
    for bot in bots:
        if bot["id"] == bot_id:
            bot_info = bot
            break
    if not bot_info:
        raise HTTPException(status_code=404, detail="Bot not found")

    # Get or create session
    if not session_id:
        session_id = generate_id()

    # Read existing conversation
    messages = read_session(session_id)

    # Add user message
    messages.append({"role": "user", "content": message})

    # Build system prompt from KB
    kb_entries = read_kb(bot_id)
    system_prompt = "You are " + bot_info["name"] + ". " + bot_info["description"] + "\n\n"
    system_prompt += "Use the following knowledge base to answer questions:\n\n"
    for entry in kb_entries:
        system_prompt += "Q: " + entry["question"] + "\n"
        system_prompt += "A: " + entry["answer"] + "\n\n"
    system_prompt += "If you don't know the answer based on the knowledge base, say so politely."

    # Call LLM
    response = call_llm(system_prompt, messages)

    # Add assistant response
    messages.append({"role": "assistant", "content": response})

    # Save session
    write_session(session_id, messages)

    return {
        "session_id": session_id,
        "response": response
    }


@app.get("/chat/session/{session_id}")
def get_session(session_id: str):
    """Get conversation history for a session."""
    messages = read_session(session_id)
    # Restore newlines
    for msg in messages:
        msg["content"] = msg["content"].replace("\\n", "\n")
    return {"session_id": session_id, "messages": messages}


# ============== RUN SERVER ==============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
