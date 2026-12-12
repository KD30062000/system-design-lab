from fastapi import FastAPI
from app.routers.product_router import router as product_router


app = FastAPI(title="Caching Lab")

app.include_router(product_router)