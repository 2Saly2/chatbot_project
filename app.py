from flask import Flask, request, jsonify, render_template
import os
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

# Chat history stored in-memory (reset on server restart)
chat_history = []

@app.route('/')
def index():
    return render_template('chat.html')  # واجهة Tailwind ديالك

@app.route('/api/chat', methods=['POST'])
def chat_api():
    data = request.get_json() or {}
    user_message = data.get("message", "")
    user_image = data.get("image_url")  # Optional image URL

    if not user_message and not user_image:
        return jsonify({"reply": "Please send a message or an image."})

    # Prepare message payload
    content = []
    if user_message:
        content.append({"type": "text", "text": user_message})
    if user_image:
        content.append({"type": "image_url", "image_url": {"url": user_image}})

    # Add user message to history
    chat_history.append({"role": "user", "content": content})

    try:
        # Send to GPT-5 Chat
        completion = client.chat.completions.create(
            model="openai/gpt-5-chat",
            messages=chat_history
        )
        # Get bot reply
        bot_reply = completion.choices[0].message.content

        # Append bot reply to history
        chat_history.append({"role": "assistant", "content": [{"type": "text", "text": bot_reply}]})

        return jsonify({"reply": bot_reply})

    except Exception as e:
        return jsonify({"reply": "Error from OpenRouter.", "error": str(e)}), 500

@app.route('/api/clear', methods=['POST'])
def clear_history():
    global chat_history
    chat_history = []
    return jsonify({"reply": "Chat history cleared."})

if __name__ == "__main__":
    app.run(debug=True)
