import asyncio
import json

class LLMStreamService:
    @staticmethod
    async def generate_manual_chunks(prompt: str):
        text = f"Manual service response for: '{prompt}'."
        for idx, word in enumerate(text.split(" ")):
            payload = {"token": word + " ", "index": idx}
            yield f"event: token\ndata: {json.dumps(payload)}\n\n"
            await asyncio.sleep(1)
            
        yield f"event: close\ndata: {json.dumps({'status': 'done'})}\n\n"

    @staticmethod
    async def generate_starlette_chunks(prompt: str):
        text = f"Library-driven service response for: '{prompt}'."
        for idx, word in enumerate(text.split(" ")):
            payload = {"token": word + " ", "index": idx}
            yield {"event": "token", "data": json.dumps(payload)}
            await asyncio.sleep(1)
            
        yield {"event": "close", "data": json.dumps({"status": "done"})}
