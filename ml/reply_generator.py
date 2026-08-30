from typing import Optional


def generate_reply(email_text: str, category: Optional[str] = None, tone: str = "professional", emotion: str = "Neutral") -> str:
    cat = (category or "").lower()
    normalized_tone = {"concise": "short"}.get((tone or "professional").lower(), (tone or "professional").lower())
    normalized_emotion = (emotion or "Neutral").lower()
    # Simple templates by category and tone
    templates = {
        "interview": {
            "professional": "Dear Sir/Madam,\n\nThank you for the invitation. I confirm that I will be available at the scheduled time.\n\nBest regards,",
            "friendly": "Hi,\n\nThanks for the invite — I can make that time. Looking forward to it!\n\nCheers,",
            "short": "Confirmed — I will attend the interview."
        },
        "work": {
            "professional": "Dear Sir/Madam,\n\nThank you for your message. I will address this and get back to you shortly.\n\nBest regards,",
            "friendly": "Hi,\n\nThanks — I'll handle this and update you soon.\n\nThanks,",
            "short": "Got it — I'll send the requested items." 
        },
        "promotion": {
            "professional": "Dear Sir/Madam,\n\nThank you for the information. I will review the offer.\n\nRegards,",
            "friendly": "Thanks for sharing — I'll check it out!",
            "short": "Thanks — noted."
        },
        "finance": {
            "professional": "Dear Sir/Madam,\n\nThank you for sending the invoice. I will review the payment details and get back to you shortly.\n\nBest regards,",
            "friendly": "Hi,\n\nThanks for sending this over. I will check the payment details and get back to you soon.\n\nBest,",
            "short": "I will review the invoice and confirm payment shortly."
        },
        "meeting": {
            "professional": "Dear Sir/Madam,\n\nThank you for reaching out. Please share a suitable time for the meeting and I will confirm my availability.\n\nBest regards,",
            "friendly": "Hi,\n\nThat sounds good. Send over a few times that work for you and I will pick one.\n\nBest,",
            "short": "Please send a suitable meeting time and I will confirm."
        }
    }

    emotional_openings = {
        "frustrated": "I understand how frustrating this situation must be, and I am sorry for the inconvenience.\n\n",
        "urgent": "I understand this is time-sensitive and will prioritize it.\n\n",
        "positive": "Thank you for the thoughtful message. It is wonderful to hear from you.\n\n",
    }

    # Pick a category match and adapt its opening to the sender's emotion.
    for key in templates.keys():
        if key in cat or key in email_text.lower():
            tone_map = templates[key]
            reply = tone_map.get(normalized_tone, tone_map.get("professional"))
            opening = emotional_openings.get(normalized_emotion)
            return opening + reply if opening and normalized_tone != "short" else reply

    # fallback generic replies
    generic = {
        "professional": "Dear Sir/Madam,\n\nThank you for your email. I will review and respond shortly.\n\nBest regards,",
        "friendly": "Hi,\n\nThanks for your message — I'll get back to you soon.\n\nThanks,",
        "short": "Thanks — I'll reply soon."
    }
    reply = generic.get(normalized_tone, generic["professional"])
    opening = emotional_openings.get(normalized_emotion)
    return opening + reply if opening and normalized_tone != "short" else reply
