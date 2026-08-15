import asyncio
import json

from fastapi import Request
import ollama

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

    @staticmethod
    async def ollama_stream_generator(prompt: str):
        try:
            model_name = "deepseek-r1:1.5b"  

            print(f"\n--- 🛰️ new request ---")
            print(f"Prompt: {prompt}")
            print(f"connect Ollama (model: {model_name})...")
    
            client = ollama.AsyncClient(host="http://localhost:11434")  # 确保 Ollama 服务在本地运行并监听正确端口
            stream = await client.chat(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                stream=True
            )

            print("connect Ollama successfully！start response：\n" + "="*30)

            full_res = ""
        
            async for chunk in stream:
                content = chunk["message"]["content"]

                print(content, end="", flush=True)

                if content:
                    yield {
                        "event": "message", 
                        "data": content
                    }
                    await asyncio.sleep(0.01)

            yield "close", json.dumps({"status": "done"})

        except Exception as e:
            yield {"event": "error", "data": f"server internal: {str(e)}"}
