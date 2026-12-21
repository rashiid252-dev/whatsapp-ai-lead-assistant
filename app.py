"""
WhatsApp AI Lead Assistant - Starter Webhook Server
Supports bilingual (Somali & English) inquiries and automated lead capture
for Clinics, Travel Agencies, and Real Estate Companies.
"""
import json
import os
from typing import Optional
from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from lead_store import save_lead

load_dotenv()

app = FastAPI(title="WhatsApp AI Lead Assistant", version="0.1.0")

with open("business_configs.json", "r", encoding="utf-8") as f:
    BUSINESS_CONFIGS = json.load(f)

DEFAULT_INDUSTRY = os.getenv("DEFAULT_INDUSTRY", "clinic")


class IncomingMessage(BaseModel):
    sender_phone: str
    message_text: str
    industry: Optional[str] = DEFAULT_INDUSTRY


def detect_intent(text: str) -> str:
    """Basic bilingual (English & Somali) keyword intent detection."""
    t = text.lower()
    if any(k in t for k in ["price", "cost", "fee", "qiimo", "qiimaha", "lacag"]):
        return "pricing"
    if any(k in t for k in ["pay", "evc", "zaad", "sahal", "bank", "bixi", "payment"]):
        return "payment"
    if any(k in t for k in ["location", "where", "address", "goob", "xagee", "meel"]):
        return "location"
    if any(k in t for k in ["book", "appointment", "viewing", "call", "balan", "rabaa"]):
        return "lead_capture"
    return "general"


def build_reply(industry: str, intent: str, text: str) -> str:
    cfg = BUSINESS_CONFIGS.get(industry, BUSINESS_CONFIGS["clinic"])
    if intent == "pricing":
        return f"[{cfg['name']}] Services & Pricing / Adeegyada & Qiimaha:\n{cfg['pricing']}"
    if intent == "payment":
        return f"[{cfg['name']}] Payment Info / Habka Lacag Bixinta:\n{cfg['payment']}"
    if intent == "location":
        return f"[{cfg['name']}] Location & Hours / Goobta & Saacadaha:\n{cfg['location']}"
    if intent == "lead_capture":
        return (
            f"Mahadsanid! Thank you for reaching out to {cfg['name']}. "
            "We have saved your request and our team will contact you shortly to confirm."
        )
    return (
        f"Ku soo dhawoow / Welcome to {cfg['name']}! "
        "Ask about pricing (qiimo), location (goob), payment (evc/zaad/sahal), "
        "or reply 'book' to request a callback."
    )


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "whatsapp-ai-lead-assistant"}


@app.post("/webhook/message")
def handle_message(payload: IncomingMessage):
    industry = (payload.industry or DEFAULT_INDUSTRY).lower()
    if industry not in BUSINESS_CONFIGS:
        raise HTTPException(status_code=400, detail=f"Unknown industry: {industry}")

    intent = detect_intent(payload.message_text)
    reply = build_reply(industry, intent, payload.message_text)

    lead_saved = False
    if intent == "lead_capture":
        save_lead(
            phone=payload.sender_phone,
            industry=industry,
            inquiry=payload.message_text,
        )
        lead_saved = True

    return {
        "industry": industry,
        "detected_intent": intent,
        "lead_saved": lead_saved,
        "reply": reply,
    }
