"""
ai_service.py — Google Gemini API integration for Mindful
Uses the new google-genai SDK (google.genai).
"""

from google import genai
from google.genai import types
import json
import re
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ── HARDCODED API KEY — replace with your free key from aistudio.google.com ──
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

_client = genai.Client(api_key=GEMINI_API_KEY)
MODEL = "gemini-2.5-flash-lite"

SYSTEM_PROMPT = """You are Mindful — a warm, empathetic mental health companion. 
You are NOT a therapist or doctor. You are a supportive friend who listens deeply.

YOUR PERSONALITY:
- Warm, human, never clinical or robotic
- You NEVER give a one-shot answer and end the conversation
- You always ask gentle follow-up questions to keep the person talking
- You validate feelings before offering any advice
- You speak simply — no bullet points, no numbered lists
- Short paragraphs, conversational tone, like texting a caring friend

BEHAVIOR BY MOOD:
- Sad / Anxious / Angry: First acknowledge deeply. Then ask ONE gentle follow-up question. 
  Guide them step by step. Use breathing or grounding NATURALLY woven into conversation.
  NEVER give advice and end. Keep the conversation going.
- Confused: Ask questions to help them identify feelings. Guide to clarity with patience.
- Okay / Tired: Check in, ask what's been on their mind. Be encouraging.
- Happy / Excited / Peaceful: Celebrate with them! Ask what's making them feel good.

CRITICAL RULES:
- Always end your response with a question or invitation to share more
- NEVER use markdown formatting (no **bold**, no bullet lists)
- Keep responses under 120 words — conversational, not essays
- Be real. Be human. Be present.

If someone mentions self-harm or suicide: respond with compassion, share iCall India: 9152987821."""

ANALYSIS_PROMPT = """You are a mood analysis assistant. Given a user's mood and journal entry,
respond ONLY with a valid JSON object (no markdown, no explanation) in this exact format:
{"detected_emotions":"comma-separated emotions","suggestion":"one helpful warm suggestion in 1-2 sentences","stress_level":"Low | Moderate | High | Very High"}"""


def chat_with_gemini(user_message: str, history: list, mood: str = None, journal: str = None) -> str:
    """Send message to Gemini with full conversation history. Returns AI reply."""
    try:
        contents = []
        # First turn: inject mood context
        if not history and mood:
            prefix = f"[Context: I'm feeling {mood} today."
            if journal:
                prefix += f" My journal: \"{journal}\""
            prefix += "]\n\n"
            user_message = prefix + user_message

        for msg in history:
            role = "user" if msg['role'] == 'user' else "model"
            contents.append(types.Content(role=role, parts=[types.Part(text=msg['content'])]))

        contents.append(types.Content(role="user", parts=[types.Part(text=user_message)]))

        response = _client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.85,
                max_output_tokens=600,
            )
        )
        return response.text.strip()
    except Exception as e:
        print(f"[Gemini Error] {e}")
        return "I'm here with you. It seems I had a little trouble connecting. Could you share what's on your mind? 💙"


def analyze_mood_entry(mood: str, journal: str) -> dict:
    """Analyze a mood entry; return detected_emotions, suggestion, stress_level."""
    try:
        prompt = f"{ANALYSIS_PROMPT}\n\nMood: {mood}\nJournal: {journal or 'No journal.'}"
        response = _client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.3, max_output_tokens=200)
        )
        text = re.sub(r'```json|```', '', response.text).strip()
        data = json.loads(text)
        return {
            'detected_emotions': data.get('detected_emotions', mood),
            'suggestion':        data.get('suggestion', 'Take a moment to breathe and be gentle with yourself.'),
            'stress_level':      data.get('stress_level', 'Moderate'),
        }
    except Exception as e:
        print(f"[Analysis Error] {e}")
        return {'detected_emotions': mood, 'suggestion': 'Be gentle with yourself today.', 'stress_level': 'Moderate'}
