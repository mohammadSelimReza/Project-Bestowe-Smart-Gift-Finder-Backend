from datetime import timedelta

LOCAL_SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=52560000),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=43800),
    "UPDATE_LAST_LOGIN": False,
    "ALGORITHM": "HS256",
    "AUTH_HEADER_TYPES": ("Bearer",),
    "AUTH_HEADER_NAME": "HTTP_AUTHORIZATION",
}