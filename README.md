# 🌿 Mindful — Mental Health Companion App

A warm, AI-powered mental health companion built with Flask + Gemini API.

---

## 🚀 Quick Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Add your Gemini API Key

Open `ai_service.py` and replace:
```python
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"
```
with your free Gemini key from https://aistudio.google.com/app/apikey

### 3. Run the app
```bash
python app.py
```

Visit: **http://localhost:5000**

---

## 📁 Project Structure

```
mindful_app/
├── app.py              # App factory & entry point
├── models.py           # SQLAlchemy DB models
├── ai_service.py       # Gemini AI integration
├── requirements.txt
├── routes/
│   ├── auth.py         # Login / Signup / Logout
│   ├── main.py         # Dashboard / History / Breathing
│   ├── chat.py         # Multi-turn AI chat
│   └── mood.py         # Mood check-in
├── templates/
│   ├── base.html       # Sidebar layout
│   ├── login.html
│   ├── signup.html
│   ├── dashboard.html  # Analytics & charts
│   ├── checkin.html    # Mood check-in flow
│   ├── chat.html       # AI chat interface
│   ├── history.html    # Past entries
│   └── breathing.html  # Breathing exercises
└── static/
    ├── css/main.css
    └── js/main.js
```

---

## ✨ Features

- **Auth**: Signup / Login / Logout with hashed passwords
- **Mood Check-in**: 9 moods with journal, AI analysis
- **AI Chat**: Multi-turn Gemini conversation, mood-aware
- **Dashboard**: Mood trend charts (Chart.js), stats
- **History**: All past entries with expandable details
- **Breathing**: 3 guided techniques with animated orb

---

## 🔑 Roles
- Student
- Professional  
- In Therapy

## 😊 Supported Moods
Sad · Anxious · Angry · Tired · Confused · Okay · Peaceful · Happy · Excited
