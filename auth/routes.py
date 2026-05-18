from fastapi import APIRouter, HTTPException, status
from auth.schemas import LoginRequest, TokenResponse, RefreshRequest
from auth.jwt_handler import (
    create_access_token,
    create_refresh_token,
    decode_token,
)


router = APIRouter()


fake_users = {
    "admin": "admin123"
}


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest):
    password = fake_users.get(data.username)

    if not password or password != data.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    return TokenResponse(
        access_token=create_access_token(data.username),
        refresh_token=create_refresh_token(data.username),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(data: RefreshRequest):
    payload = decode_token(data.refresh_token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )

    username = payload.get("sub")

    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token payload",
        )

    return TokenResponse(
        access_token=create_access_token(username),
        refresh_token=create_refresh_token(username),
    )
