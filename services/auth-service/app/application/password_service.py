import base64
import hashlib
import hmac
import secrets


class PasswordService:
    algorithm = "pbkdf2_sha256"
    iterations = 390_000
    salt_bytes = 16

    def hash_password(self, password: str) -> str:
        salt = secrets.token_bytes(self.salt_bytes)
        digest = self._derive(password=password, salt=salt)
        return ":".join(
            [
                self.algorithm,
                str(self.iterations),
                self._encode(salt),
                self._encode(digest),
            ]
        )

    def verify_password(self, password: str, password_hash: str) -> bool:
        algorithm, iterations, salt, expected_digest = password_hash.split(":")
        if algorithm != self.algorithm:
            return False

        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            self._decode(salt),
            int(iterations),
        )

        return hmac.compare_digest(self._encode(digest), expected_digest)

    def _derive(self, password: str, salt: bytes) -> bytes:
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            self.iterations,
        )

    @staticmethod
    def _encode(value: bytes) -> str:
        return base64.urlsafe_b64encode(value).decode("ascii")

    @staticmethod
    def _decode(value: str) -> bytes:
        return base64.urlsafe_b64decode(value.encode("ascii"))
