from fastapi import FastAPI
import os
import asyncio
from fastapi import HTTPException, Response, Request
import uuid

app = FastAPI()

SERVER_ID=os.getenv("SERVER_ID","1")
sessions={}

@app.get("/api/hello")
def get_hello():
    return {"message": f"Hello from Server {SERVER_ID}"}

@app.get("/api/slow")
async def get_slow_api(delay:float=5):
    await asyncio.sleep(delay)

    return{
        "server":SERVER_ID,
        "delay":delay
    }

@app.post("/api/login")
def login(response:Response):
    session_id=str(uuid.uuid4())

    sessions[session_id]={
        "username":"Koushik"
    }

    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True
    )

    return{
        "message":"Login Successsfully",
        "server":SERVER_ID
    }

@app.get("/api/profile")
def get_profile(request:Request):
    session_id=request.cookies.get('session_id')

    if session_id not in sessions:
        raise HTTPException(
            status_code=401,
            detail=f"Session not found in {SERVER_ID}"
        )
    return {
        "message":"Authenticated Successfully",
        "user":sessions[session_id],
        "server":SERVER_ID
    }