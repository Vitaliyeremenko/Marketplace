import base64
import hashlib
import hmac
import json
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any


class JwtService:
    def __init__(self, issuer: str, audience: str, secret: str, ttl_seconds: int):
        self.issuer = issuer
        self.audience = audience
        self.secret = secret.encode("utf-8")
        self.ttl_seconds = ttl_seconds
        self.revoked_token_ids: set[str] = set()

    def issue_access_token(self, subject: str, username: str, roles: tuple[str, ...]) -> tuple[str, datetime, str]:
        issued_at = datetime.now(UTC)
        expires_at = issued_at + timedelta(seconds=self.ttl_seconds)
        token_id = secrets.token_urlsafe(16)

        payload = {
            "iss": self.issuer,
            "aud": self.audience,
            "sub": subject,
            "username": username,
            "roles": list(roles),
            "iat": int(issued_at.timestamp()),
            "exp": int(expires_at.timestamp()),
            "jti": token_id,
            "typ": "access",
        }

        return self._encode(payload), expires_at, token_id

    def revoke(self, token_id: str) -> None:
        self.revoked_token_ids.add(token_id)

    def decode(self, token: str) -> dict[str, Any]:
        header_b64, payload_b64, signature_b64 = token.split(".")
        signed_part = f"{header_b64}.{payload_b64}".encode("ascii")
        expected_signature = self._sign(signed_part)
        actual_signature = self._base64url_decode(signature_b64)

        if not hmac.compare_digest(expected_signature, actual_signature):
            raise ValueError("Invalid token signature")

        payload = json.loads(self._base64url_decode(payload_b64))
        now = int(datetime.now(UTC).timestamp())

        if payload.get("exp", 0) < now:
            raise ValueError("Token expired")
        if payload.get("iss") != self.issuer or payload.get("aud") != self.audience:
            raise ValueError("Invalid token claims")
        if payload.get("jti") in self.revoked_token_ids:
            raise ValueError("Token revoked")
        return payload

    def _encode(self, payload: dict[str, Any]) -> str:
        header = {"alg": "HS256", "typ": "JWT"}
        header_b64 = self._base64url_json(header)
        payload_b64 = self._base64url_json(payload)
        signed_part = f"{header_b64}.{payload_b64}".encode("ascii")
        signature_b64 = self._base64url_encode(self._sign(signed_part))
        return f"{header_b64}.{payload_b64}.{signature_b64}"

    def _sign(self, payload: bytes) -> bytes:
        return hmac.new(self.secret, payload, hashlib.sha256).digest()

    @staticmethod
    def _base64url_json(value: dict[str, Any]) -> str:
        raw = json.dumps(value, separators=(",", ":")).encode("utf-8")
        return JwtService._base64url_encode(raw)

    @staticmethod
    def _base64url_encode(value: bytes) -> str:
        return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")

    @staticmethod
    def _base64url_decode(value: str) -> bytes:
        padding = "=" * (-len(value) % 4)
        return base64.urlsafe_b64decode(value + padding)
