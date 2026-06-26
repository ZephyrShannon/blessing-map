from fastapi import APIRouter, Depends, HTTPException, Response, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.security import create_session, delete_session, get_user_id_from_session, hash_password, verify_password
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.user import UserResponse, UserRegister, UserLogin
from app.utils.wechat import get_wechat_access_token, get_wechat_auth_url, get_wechat_user_info
from app.utils.email import generate_verification_token, send_verification_email

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register")
async def register(user_data: UserRegister, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="该邮箱已被注册")

    verification_token = generate_verification_token()
    hashed_password = hash_password(user_data.password)

    user = User(
        email=user_data.email,
        password=hashed_password,
        nickname=user_data.nickname,
        email_verification_token=verification_token,
        is_active=False,
        email_verified=False
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    try:
        send_verification_email(user_data.email, verification_token)
    except Exception:
        pass

    return {"message": "注册成功，请查收验证邮件"}


@router.get("/verify-email")
async def verify_email(token: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email_verification_token == token))
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=400, detail="验证链接无效或已过期")

    user.email_verified = True
    user.is_active = True
    user.email_verification_token = None
    await db.commit()

    return {"message": "邮箱验证成功"}


@router.post("/login")
async def login(user_data: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == user_data.email))
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=401, detail="邮箱或密码错误")

    if not verify_password(user_data.password, user.password):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")

    if not user.email_verified:
        raise HTTPException(status_code=403, detail="请先验证邮箱")

    session_id = create_session(user.id)
    response = Response(content='{"message":"登录成功"}', media_type='application/json')
    response.set_cookie(key="session_id", value=session_id, httponly=True, max_age=86400, samesite='lax')
    return response


@router.get("/wechat/url")
async def get_wechat_login_url():
    url = get_wechat_auth_url()
    return {"url": url}


@router.get("/wechat/callback")
async def wechat_login_callback(code: str, db: AsyncSession = Depends(get_db)):
    token_data = get_wechat_access_token(code)
    if "errcode" in token_data:
        raise HTTPException(status_code=400, detail="微信授权失败")

    access_token = token_data["access_token"]
    openid = token_data["openid"]

    user_info = get_wechat_user_info(access_token, openid)
    if "errcode" in user_info:
        raise HTTPException(status_code=400, detail="获取用户信息失败")

    result = await db.execute(select(User).where(User.openid == openid))
    user = result.scalars().first()

    if not user:
        user = User(
            openid=openid,
            nickname=user_info.get("nickname"),
            avatar=user_info.get("headimgurl"),
            is_active=True,
            email_verified=True
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    session_id = create_session(user.id)
    response = Response(content='<script>window.close()</script>')
    response.set_cookie(key="session_id", value=session_id, httponly=True, max_age=86400)
    return response


async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)) -> User:
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(status_code=401, detail="未登录")

    user_id = get_user_id_from_session(session_id)
    if not user_id:
        raise HTTPException(status_code=401, detail="登录已过期")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="账户未激活")

    return user


@router.post("/logout")
async def logout(request: Request):
    session_id = request.cookies.get("session_id")
    if session_id:
        delete_session(session_id)
    response = Response(content='{"message":"退出成功"}', media_type='application/json')
    response.delete_cookie(key="session_id")
    return response


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(user: User = Depends(get_current_user)):
    return user