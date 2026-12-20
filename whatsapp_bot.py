"""WhatsApp bot (Twilio WhatsApp Sandbox). Runs 24/7 on a server; buyers get AI replies directly.
Run:  uvicorn whatsapp_bot:app --host 0.0.0.0 --port 8000
Then expose it (ngrok / Render) and set Twilio sandbox webhook to  https://<host>/whatsapp"""
from collections import defaultdict

from fastapi import FastAPI, Form
from fastapi.responses import Response
from xml.sax.saxutils import escape

import agent

app = FastAPI()
HISTORY = defaultdict(list)   # per-buyer memory (in-memory for the demo)


@app.post("/whatsapp")
async def whatsapp(Body: str = Form(...), From: str = Form(...)):
    hist = HISTORY[From][-10:]
    text = agent.reply(hist, Body)
    HISTORY[From] += [{"role": "user", "content": Body},
                      {"role": "assistant", "content": text}]
    xml = f"<?xml version='1.0' encoding='UTF-8'?><Response><Message>{escape(text)}</Message></Response>"
    return Response(content=xml, media_type="application/xml")


@app.get("/")
def health():
    return {"status": "PropCopilot PK running"}
