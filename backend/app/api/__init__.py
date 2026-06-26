from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.addresses import router as addresses_router
from app.api.persons import router as persons_router
from app.api.blessings import router as blessings_router
from app.api.favorites import router as favorites_router

__all__ = ["auth_router", "users_router", "addresses_router", "persons_router", "blessings_router", "favorites_router"]
