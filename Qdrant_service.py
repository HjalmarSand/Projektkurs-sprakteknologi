from fastapi import FastAPI
from Qdrant_searcher import QdrantSearcher
import json

app = FastAPI()

# Create a neural searcher instance
with open('settings.json') as f:
    settings = json.load(f)[0]
neural_searcher = QdrantSearcher(settings, limit=10)


@app.get("/api/search")
def search_entry(q: str):
    return {"result": neural_searcher.search(text=q)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)