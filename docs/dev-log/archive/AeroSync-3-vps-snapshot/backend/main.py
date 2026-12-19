from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

load_dotenv()

from backend.routers import auth, strava, activities

app = FastAPI(title="AeroSync API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(strava.router)
app.include_router(activities.router)

# Mount frontend static dashboard
app.mount("/", StaticFiles(directory="/opt/aerosync/static", html=True), name="static")
