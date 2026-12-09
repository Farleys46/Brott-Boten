import asyncio

import httpx
import logfire

from backend.data_models import RagResponse
from backend.model import nvidia_model


logfire.configure(send_to_logfire="if-token-present")

model = nvidia_model()
BASE_URL = "http://127.0.0.1:8000"


async def fraga_brottboten(fraga: str) -> RagResponse:
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=60) as client:
        response = await client.post("/chat", json={"question": fraga})
        response.raise_for_status()
        return RagResponse.model_validate(response.json())


if __name__ == "__main__":
    svar = asyncio.run(fraga_brottboten("Vad är straffet för stöld?"))
    print(svar.answer)
    print(svar.sources)