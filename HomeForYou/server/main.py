from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.routes import authRouter, cityRouter, neighborhood, propertyRouter, userRouter

app = FastAPI(
    title="HomeForYou API",
    description="API for a real estate application.",
    version="1.0.0",
)

origins = [
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Authorization"],
)

app.include_router(authRouter.router)
app.include_router(propertyRouter.router)
app.include_router(cityRouter.router)
app.include_router(neighborhood.router)
app.include_router(userRouter.router)


@app.get("/")
def read_root():
    """Root endpoint."""
    return {"message": "Welcome to the HomeForYou API"}
