from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database import get_pool
from app import auth
from app import products
import uvicorn

@asynccontextmanager
async def lifespan(app: FastAPI):
    await get_pool()
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(auth.router)
app.include_router(products.router)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    return FileResponse("static/index.html")
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)