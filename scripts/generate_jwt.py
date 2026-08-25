from datetime import datetime, timedelta, timezone
import os

import jwt

secret = os.getenv("JWT_SECRET", "dev-only-secret-change-me-32-bytes-min")
algorithm = os.getenv("JWT_ALGORITHM", "HS256")
subject = os.getenv("JWT_SUBJECT", "demo-user")

now = datetime.now(timezone.utc)
payload = {
    "sub": subject,
    "iat": int(now.timestamp()),
    "exp": int((now + timedelta(minutes=30)).timestamp()),
}

aud = os.getenv("JWT_AUDIENCE")
iss = os.getenv("JWT_ISSUER")
if aud:
    payload["aud"] = aud
if iss:
    payload["iss"] = iss

print(jwt.encode(payload, secret, algorithm=algorithm))
