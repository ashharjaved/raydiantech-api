from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
import os

try:
    # load .env in local dev (ignored in prod)
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

app = FastAPI(title="RaydianTech Test API")

# CORS
allowed = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()]
if not allowed:
    allowed = ["*"]  # dev-friendly; tighten in prod

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

# WhatsApp webhook (GET verify + POST receive)
VERIFY_TOKEN = os.getenv("META_VERIFY_TOKEN", "")

@app.get("/webhook/whatsapp")
def verify(
    hub_mode: str | None = Query(None, alias="hub.mode"),
    hub_challenge: str | None = Query(None, alias="hub.challenge"),
    hub_verify_token: str | None = Query(None, alias="hub.verify_token"),
):
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        # Meta expects the raw challenge as the body
        # FastAPI will serialize int/string nicely
        try:
            return int(hub_challenge) if hub_challenge is not None else 0
        except ValueError:
            return hub_challenge or ""
    raise HTTPException(status_code=403, detail="Verification failed")

@app.post("/webhook/whatsapp")
async def receive(request: Request):
    body = await request.json()
    # TODO: handle messages/status updates
    return {"received": True, "has_entry": "entry" in body}
