
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.base import Base
from app.database.session import engine

from app.core.redis import close_redis

from app.modules.users import models
from app.modules.auth.routes import router as auth_router, otp_router
from app.modules.users.router import router as users_router
from app.modules.mock.routes import router as mock_router
from app.modules.reporters.router import router as reporter_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        yield
    finally:
        await close_redis()


app = FastAPI(
    title="MSR News Backend",
    description="MSR Telugu News Backend API",
    version="1.0.0",
    lifespan=lifespan,
)


Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(otp_router)
app.include_router(users_router)
app.include_router(mock_router)
app.include_router(reporter_router)
