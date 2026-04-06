from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routes import data, analysis

app = FastAPI()

# Add CORS middleware to allow the React frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, replace with specific frontend domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "OSINT API running. Visit /docs"}


@app.on_event("startup")
def startup_event():
    # Create the database table and seed sample data for fresh environments.
    init_db()

app.include_router(data.router, prefix="/api")
app.include_router(analysis.router, prefix="/api")
