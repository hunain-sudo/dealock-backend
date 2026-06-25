from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")

@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "DeaLock API Running ✅"})

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()

    prompt = f"""
You are an expert startup pitch evaluator with 20 years of venture capital experience.
Analyze this startup pitch carefully and return ONLY a valid JSON object.

PITCH DETAILS:
Startup Name: {data.get('startup_name', '')}
Industry: {data.get('industry', '')}
Problem: {data.get('problem', '')}
Solution: {data.get('solution', '')}
Target Market: {data.get('target_market', '')}
Business Model: {data.get('business_model', '')}
Competitive Advantage: {data.get('competitive_advantage', '')}
Funding Required: {data.get('funding_required', '')}

Return ONLY this exact JSON format with no extra text, no markdown, no backticks:
{{
  "overall_score": 7.5,
  "overall_class": "Good",
  "scores": {{
    "clarity": 8.0,
    "solution": 7.5,
    "market": 7.0,
    "business_model": 6.5
  }},
  "personas": [
    {{
      "name": "Analytical Investor",
      "icon": "📊",
      "rating": 4,
      "interest": "Yes",
      "feedback": "Write 3-4 sentences of specific data-driven feedback here focusing on market size and financials."
    }},
    {{
      "name": "Critical Reviewer",
      "icon": "🔍",
      "rating": 3,
      "interest": "Maybe",
      "feedback": "Write 3-4 sentences of critical feedback here identifying weaknesses and risks."
    }},
    {{
      "name": "Supportive Mentor",
      "icon": "🤝",
      "rating": 4,
      "interest": "Yes",
      "feedback": "Write 3-4 sentences of encouraging constructive feedback here focusing on strengths."
    }},
    {{
      "name": "Risk-Averse Evaluator",
      "icon": "🛡️",
      "rating": 3,
      "interest": "Maybe",
      "feedback": "Write 3-4 sentences of conservative feedback here focusing on business model viability."
    }}
  ]
}}
"""

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()

        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        result = json.loads(text)
        return jsonify(result)

    except json.JSONDecodeError as e:
        return jsonify({"error": f"JSON parse error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)