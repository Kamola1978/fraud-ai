"""API-kalit tekshiruvi."""
import os
import secrets

from fastapi import Header, HTTPException, status


def check_api_key(x_api_key: str = Header(default="")):
    expected = os.getenv("FRAUD_API_KEY", "dev-key")
    if not secrets.compare_digest(x_api_key.encode(), expected.encode()):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "API kaliti noto'g'ri")
