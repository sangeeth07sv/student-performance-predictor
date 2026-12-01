from fastapi import FastAPI
from train import router

app = FastAPI()
app.include_router(router)
