from fastapi import FastAPI
from backend.api.routes import auth, results
from database.db import create_tables

# Create database tables on startup
create_tables()

app = FastAPI()

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(results.router, prefix="/api/results", tags=["Results"])

@app.get("/")
def read_root():
    return {"message": "AI Interviewer Backend"}
