import logfire
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from backend.agent import svara
from backend.data_models import RagResponse

# Logfire setup
logfire.configure(send_to_logfire="if-token-present")
logfire.instrument_pydantic_ai()


# FastAPI setup
app = FastAPI(
    title="BrottBoten API",
    description="RAG-API för Brottboten, svarar frågor om BrottsBalken.",
)

logfire.instrument_fastapi(app)

class ChatRequest(BaseModel):
    # Kontrollera att frågan är minst 2 tecken lång. 
    question: str = Field(..., min_length=2, description="Fråga om BrottsBalken")
    

# Health check för APIet
@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}

# Endpoint för frågorna, kör rag agenten och returnerar svaret och källan. 
@app.post("/chat", response_model=RagResponse)
async def chat(request: ChatRequest) -> RagResponse:
    try:
        return await svara(request.question)
    except Exception as e:
        logfire.error("Fel vid Rag-anropet", error=str(e), question=request.question)
        raise HTTPException(status_code=500, detail=f"Fel vid Rag-anropet: {e}")