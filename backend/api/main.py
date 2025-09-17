from fastapi import FastAPI
from backend.api.routes import auth #, judge0 # judge0 is commented out as it does not exist
from database.db import create_tables

# Create database tables on startup
create_tables()

app = FastAPI()

# app.include_router(judge0.router)
app.include_router(auth.router, prefix="/auth")

@app.get("/")
def read_root():
    return {"message": "AI Interviewer Backend"}
