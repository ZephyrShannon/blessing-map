from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth_router, users_router, addresses_router, persons_router, blessings_router, favorites_router
from app.db.session import Base, engine

app = FastAPI(title="DAO Web", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(addresses_router)
app.include_router(persons_router)
app.include_router(blessings_router)
app.include_router(favorites_router)


@app.get("/")
async def root():
    return {"message": "DAO Web API"}


@app.middleware("http")
async def add_session_to_request(request: Request, call_next):
    session_id = request.cookies.get("session_id")
    request.state.session_id = session_id
    response = await call_next(request)
    return response


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.on_event("shutdown")
async def shutdown():
    await engine.dispose()
