import os
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

project_folder = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(project_folder, '.env'))

app = Flask(__name__)

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")

# ==========================================
# Function 1
# ==========================================
@app.route('/')
def home():
    return render_template('Index.html')


# ==========================================
# function 2
# ==========================================
def create_prompt(user_data):
    goal = user_data.get('goal', 'Software Developer')
    current_level = user_data.get('level', 'Beginner')
    hours_per_day = user_data.get('hours', '2')

    prompt = f"""
    तुम एक अनुभवी करियर काउंसलर और टेक मेंटर हो।
    एक छात्र जिसका लक्ष्य '{goal}' बनना है, जो अभी '{current_level}' स्तर पर है और रोज़ '{hours_per_day}' घंटे पढ़ाई कर सकता है, उसके लिए एक प्रैक्टिकल रोडमैप बनाओ।

    उत्तर को केवल इन 3 भागों में और साफ बुलेट पॉइंट्स में दो:
    1. **अगले 3 महीने का प्लान (महीने के हिसाब से)**
    2. **सीखने के लिए टॉप 3 फ्री रिसोर्सेज (YouTube/Websites के नाम)**
    3. **रिज्यूमे के लिए 2 मिनी-प्रोजेक्ट आइडियाज़**
    """
    return prompt

# ==========================================
# Function 3
# ==========================================
def get_ai_roadmap(prompt):
    if not OPENROUTER_API_KEY:
        return "त्रुटि: .env फ़ाइल से OPENROUTER_API_KEY लोड नहीं हो पाई है।"

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY.strip()}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://pythonanywhere.com",
        "X-Title": "AI Roadmap Generator"
    }
    payload = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}]
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data['choices'][0]['message']['content']
    except requests.exceptions.HTTPError:
        return f"API Error ({response.status_code}): {response.text}"
    except Exception as e:
        return f"त्रुटि आई है: {str(e)}"


# ==========================================
# Function 4
# ==========================================
@app.route('/generate', methods=['POST'])
def generate():
    user_data = request.json
    final_prompt = create_prompt(user_data)
    roadmap_text = get_ai_roadmap(final_prompt)
    return jsonify({"roadmap": roadmap_text})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8081)
