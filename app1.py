import os
import json
import requests

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv

# =========================================================
# LOAD ENV VARIABLES
# =========================================================

load_dotenv()

# =========================================================
# FLASK APP
# =========================================================

app = Flask(__name__)
CORS(app)

# =========================================================
# OPENROUTER CONFIG
# =========================================================

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

if not OPENROUTER_API_KEY:
    raise ValueError(
        "OPENROUTER_API_KEY is missing! Add it to your .env file."
    )

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# =========================================================
# HOME ROUTE
# =========================================================

@app.route("/")
def home():
    return render_template("index.html")

# =========================================================
# AI CONTENT GENERATOR
# =========================================================

@app.route("/generate", methods=["POST"])
def generate_content():

    try:
        data = request.get_json()

        topic = data.get("topic", "")
        industry = data.get("industry", "")
        platform = data.get("platform", "")
        tone = data.get("tone", "")

        if not topic:
            return jsonify({
                "success": False,
                "message": "Topic is required"
            }), 400

        # =================================================
        # PROMPT
        # =================================================

        prompt = f"""
You are an expert digital marketing strategist.

Generate:
1. Advertisement content
2. Social media caption
3. Marketing tagline
4. SEO keywords
5. Hashtags
6. Competitor-style inspiration

Topic: {topic}
Industry: {industry}
Platform: {platform}
Tone: {tone}

Also mention:
- Which famous brands use similar marketing
- What style they use
- Best CTA

Response should be professional and modern.
"""

        # =================================================
        # API REQUEST
        # =================================================

        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "openai/gpt-3.5-turbo",
            "messages": [
                {
                    "role": "system",
                    "content": "You are a professional AI marketing assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.8,
            "max_tokens": 1000
        }

        response = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload
        )

        result = response.json()

        # =================================================
        # ERROR HANDLING
        # =================================================

        if "error" in result:
            return jsonify({
                "success": False,
                "message": result["error"]
            }), 500

        ai_response = result["choices"][0]["message"]["content"]

        # =================================================
        # RETURN RESPONSE
        # =================================================

        return jsonify({
            "success": True,
            "response": ai_response
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

# =========================================================
# RUN APP
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)