import requests

from app.core.config import settings


def get_wechat_auth_url() -> str:
    url = "https://open.weixin.qq.com/connect/qrconnect"
    params = {
        "appid": settings.WECHAT_APP_ID,
        "redirect_uri": settings.WECHAT_REDIRECT_URI,
        "response_type": "code",
        "scope": "snsapi_login",
        "state": "STATE",
    }
    return f"{url}?{'&'.join(f'{k}={v}' for k, v in params.items())}#wechat_redirect"


def get_wechat_access_token(code: str) -> dict:
    url = "https://api.weixin.qq.com/sns/oauth2/access_token"
    params = {
        "appid": settings.WECHAT_APP_ID,
        "secret": settings.WECHAT_APP_SECRET,
        "code": code,
        "grant_type": "authorization_code",
    }
    response = requests.get(url, params=params)
    return response.json()


def get_wechat_user_info(access_token: str, openid: str) -> dict:
    url = "https://api.weixin.qq.com/sns/userinfo"
    params = {
        "access_token": access_token,
        "openid": openid,
        "lang": "zh_CN",
    }
    response = requests.get(url, params=params)
    return response.json()
