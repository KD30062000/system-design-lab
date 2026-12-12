from fastapi import FastAPI
import os
import asyncio
from fastapi import HTTPException, Response, Request
import uuid

database_connected=True
app = FastAPI()

SERVER_ID=os.getenv("SERVER_ID","1")
sessions={}

@app.get("/api/hello")
def get_hello():
    if not database_connected:
        raise HTTPException(
            status_code=503,
            detail=f"Database unavailable at {SERVER_ID}"
        )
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

@app.post("/simulate_failure")
def simulate_failure():
    global database_connected
    database_connected=False
    return{
        "message":"Database connection lost"
    }

@app.post("/simulate_recovery")
def simulate_recovery():
    global database_connected
    database_connected=True
    return{
        "message":"Database connection restored"
    }

@app.get("/live")
def liveness():
    return{
        "status":"alive",
        "server":SERVER_ID
    }

@app.get("/ready")
def readiness():
    if not database_connected:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )
    return{
        "status":"ready",
        "server":SERVER_ID
    }
