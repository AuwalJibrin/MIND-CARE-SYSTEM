from textblob import TextBlob
import random

def analyze_sentiment(text):
    blob = TextBlob(text)
    score = blob.sentiment.polarity
    if score > 0.1:
        return score, 'Positive'
    elif score < -0.1:
        return score, 'Negative'
    else:
        return score, 'Neutral'

def detect_risk(text):
    risk_keywords = ['suicide', 'kill myself', 'end my life', 'hopeless', 'self-harm', 'don\'t want to live']
    text_lower = text.lower()
    for word in risk_keywords:
        if word in text_lower:
            return True
    return False

def get_ai_response(user_message, sentiment_label):
    # This is a placeholder for a real LLM integration.
    # In a production app, you would call OpenAI/HuggingFace API here.
    
    responses = {
        'Positive': [
            "That's wonderful to hear! I'm glad things are going well for you.",
            "It's great to see you in such a positive space. What's contributing to this today?",
            "Keep that positive energy going! Thank you for sharing."
        ],
        'Neutral': [
            "I'm here to listen. Tell me more about how you're feeling.",
            "I see. How does that make you feel?",
            "Thank you for sharing that with me. What's on your mind?"
        ],
        'Negative': [
            "I'm sorry you're feeling this way. It's okay to have tough days.",
            "That sounds really difficult. Would you like to talk more about it?",
            "I'm here for you. Remember that you don't have to carry this alone."
        ],
        'HighRisk': [
            "I'm very concerned about what you're saying. Please know that help is available and you're not alone.",
            "I want to make sure you're safe. Please consider reaching out to a professional or a crisis hotline immediately.",
            "It sounds like you're going through a lot of pain. Please reach out to your therapist or the emergency resources listed on your dashboard."
        ]
    }
    
    if detect_risk(user_message):
        return random.choice(responses['HighRisk']), True
    
    return random.choice(responses[sentiment_label]), False
