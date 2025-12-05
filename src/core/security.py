from dataclasses import dataclass
from fastapi import Header, HTTPException, status, Depends
from jose import jwt, JWTError

from .config import settings


@dataclass
class AuthUser:
    user_id: str
    roles: list[str] | None = None


def get_current_user(
    authorization: str = Header(..., alias="Authorization"),
) -> AuthUser:
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header",
        )

    token = authorization.split(" ", 1)[1]

    options = {"verify_aud": settings.JWT_AUDIENCE is not None}
    try:
        decode_kwargs: dict = {
            "key": settings.IAM_PUBLIC_KEY,
            "algorithms": [settings.JWT_ALGORITHM],
            "options": options,
        }
        if settings.JWT_ISSUER:
            decode_kwargs["issuer"] = settings.JWT_ISSUER
        if settings.JWT_AUDIENCE:
            decode_kwargs["audience"] = settings.JWT_AUDIENCE

        payload = jwt.decode(token, **decode_kwargs)

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    user_id = payload.get("sub") or payload.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing subject",
        )

    roles = payload.get("roles") or payload.get("role") or []
    if isinstance(roles, str):
        roles = [roles]

    return AuthUser(user_id=user_id, roles=roles)


def get_current_user_dep(
    authorization: str = Header(..., alias="Authorization"),
) -> AuthUser:
    return get_current_user(authorization)
