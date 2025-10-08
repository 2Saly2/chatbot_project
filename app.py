# app.py
from flask import Flask, request, jsonify, render_template
import os, json
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise RuntimeError("OPENROUTER_API_KEY not set. Put your key in .env")

# Initialize OpenRouter client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY
)

app = Flask(__name__)

HISTORY_FILE = "chat_history.json"

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

chat_history = load_history()

@app.route('/')
def index():
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def chat_api():
    global chat_history
    data = request.get_json() or {}
    user_message = data.get("message", "")
    user_image = data.get("image_url")

    if not user_message and not user_image:
        return jsonify({"reply": "Please send a message or an image."})

    content = []
    if user_message:
        content.append({"type": "text", "text": user_message})
    if user_image:
        content.append({"type": "image_url", "image_url": {"url": user_image}})

    chat_history.append({"role": "user", "content": content})

    try:
        completion = client.chat.completions.create(
            model="openai/gpt-5-chat",
            messages=chat_history
        )

        bot_reply = completion.choices[0].message.content
        chat_history.append({
            "role": "assistant",
            "content": [{"type": "text", "text": bot_reply}]
        })
        save_history(chat_history)
        return jsonify({"reply": bot_reply})

    except Exception as e:
        return jsonify({"reply": "Error from OpenRouter.", "error": str(e)}), 500

@app.route('/api/clear', methods=['POST'])
def clear_history():
    global chat_history
    chat_history = []
    save_history(chat_history)
    return jsonify({"reply": "Chat history cleared."})

if __name__ == "__main__":
    app.run(debug=True)

    # ttt
