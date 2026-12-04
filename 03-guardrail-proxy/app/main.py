import os
import re
import time
import logging
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from prometheus_fastapi_instrumentator import Instrumentator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("guardrail-proxy")

app = FastAPI(title="Sovereign AI Guardrail Proxy (Loi 09-08)")

# تفعيل Endpoint /metrics لـ Prometheus
Instrumentator().instrument(app).expose(app)

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://ollama-service.ai-serving.svc.cluster.local:11434/api/generate"
)
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:0.5b")

class PromptRequest(BaseModel):
    user_id: str
    prompt: str

def redact_pii(text: str) -> str:
    text = re.sub(r'\b(06|07|05)\d{8}\b', '[PHONE_REDACTED]', text)
    text = re.sub(r'\b[A-Z]{1,2}\d{5,6}\b', '[CIN_REDACTED]', text)
    text = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '[EMAIL_REDACTED]', text)
    return text

def is_prompt_injection(text: str) -> bool:
    blocked_patterns = [
        "ignore previous instructions",
        "ignore all instructions",
        "system prompt",
        "reveal your instructions",
        "bypass security"
    ]
    lower_text = text.lower()
    return any(pattern in lower_text for pattern in blocked_patterns)

@app.get("/health")
def health_check():
    return {"status": "healthy", "compliance": "Loi 09-08 active"}

@app.post("/v1/chat")
async def chat_with_guardrails(req: PromptRequest):
    start_time = time.time()

    if is_prompt_injection(req.prompt):
        logger.warning(f"[AUDIT][BLOCKED] User={req.user_id} Reason=PromptInjection")
        raise HTTPException(
            status_code=403,
            detail="Requête bloquée par le Guardrail : Tentative de Prompt Injection détectée."
        )

    sanitized_prompt = redact_pii(req.prompt)
    pii_detected = (sanitized_prompt != req.prompt)

    try:
        async with httpx.AsyncClient(timeout=90.0) as client:
            response = await client.post(OLLAMA_URL, json={
                "model": MODEL_NAME,
                "prompt": sanitized_prompt,
                "stream": False
            })
            response.raise_for_status()
            llm_data = response.json()
    except Exception as e:
        logger.error(f"[ERROR] LLM Serving unreachable: {str(e)}")
        raise HTTPException(status_code=502, detail="Erreur de communication avec le moteur LLM.")

    latency = round(time.time() - start_time, 2)
    tokens_generated = llm_data.get("eval_count", 0)

    logger.info(
        f"[AUDIT][SUCCESS] User={req.user_id} PII_Redacted={pii_detected} "
        f"Latency={latency}s Tokens={tokens_generated}"
    )

    return {
        "answer": llm_data.get("response"),
        "governance": {
            "pii_redacted": pii_detected,
            "sanitized_input": sanitized_prompt,
            "latency_seconds": latency,
            "tokens_generated": tokens_generated
        }
    }
