from fastapi import FastAPI

app = FastAPI(title="Simple FastAPI Test")

@app.get("/")
async def home():
    return {"message": "FastAPI is running!"}
