from fastapi import FastAPI
import os

app = FastAPI()

SERVER_ID=os.getenv("SERVER_ID","1")

@app.get("/api/hello")
def get_hello():
    return {"message": f"Hello from Server {SERVER_ID}"}