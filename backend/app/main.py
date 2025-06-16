from fastapi import FastAPI, HTTPException
import httpx, os

app = FastAPI()

QUIZ_API_URL = "https://quizapi.io/api/v1/questions"
API_KEY = os.getenv("QUIZ_API_KEY")

@app.get("/")
async def get_external_quiz(limit: int = 10, category: str = "Linux"):
    headers = {"X-Api-Key": API_KEY}
    params = {"limit": limit, "category": category}

    async with httpx.AsyncClient() as client:
        response = await client.get(QUIZ_API_URL, headers=headers, params=params)

    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail="Erreur API externe")

    return response.json()
