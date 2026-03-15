from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine
from . import models
from .routers import auth_router, course_router, progress_router

# Create all DB tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LMS API",
    description="Learning Management System API for course delivery",
    version="1.0.0"
)

# Enable CORS for frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Routers
app.include_router(auth_router.router)
app.include_router(course_router.router)
app.include_router(course_router.enroll_router)
app.include_router(progress_router.progress_action_router)
app.include_router(progress_router.router)

@app.get("/")
def root():
    return {"message": "Welcome to the LMS API"}