from typing import Optional
import redis
import hashlib
import secrets

from app.core.config import settings

redis_client = redis.Redis.from_url(settings.REDIS_URL)


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    pwd_hash = hashlib.sha256((password + salt).encode()).hexdigest()
    return f"{salt}${pwd_hash}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        salt, pwd_hash = hashed_password.split('$')
        computed_hash = hashlib.sha256((plain_password + salt).encode()).hexdigest()
        return secrets.compare_digest(computed_hash, pwd_hash)
    except:
        return False


def create_session(user_id: int) -> str:
    import uuid
    session_id = str(uuid.uuid4())
    redis_client.setex(f"session:{session_id}", settings.SESSION_EXPIRE_TIME, user_id)
    return session_id


def get_user_id_from_session(session_id: str) -> Optional[int]:
    user_id = redis_client.get(f"session:{session_id}")
    if user_id:
        redis_client.expire(f"session:{session_id}", settings.SESSION_EXPIRE_TIME)
        return int(user_id)
    return None


def delete_session(session_id: str) -> None:
    redis_client.delete(f"session:{session_id}")