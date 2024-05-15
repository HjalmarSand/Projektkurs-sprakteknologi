from fastapi import FastAPI
from neural_searcher import NeuralSearcher

app = FastAPI()

# Create a neural searcher instance
print("Please enter the volume use wish to use, for example: 2, 4 or wikidata:")
input_volume = input()
COLLECTION_NAME = "collection_volume" + input_volume #If changed, also change in Qdrant_uploader.py 
neural_searcher = NeuralSearcher(collection_name=COLLECTION_NAME)


@app.get("/api/search")
def search_startup(q: str):
    return {"result": neural_searcher.search(text=q)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)