"""A class for hashing data"""

import asyncio

import bcrypt


class Hash:
    """Hash and verify.

    bcrypt is slow on purpose, so it runs in a thread. Otherwise every other
    request would wait for it.
    """

    @staticmethod
    async def hash(password: str) -> str:
        """Hashes a plain text password."""
        hashed = await asyncio.to_thread(
            bcrypt.hashpw, password.encode(), bcrypt.gensalt()
        )
        return hashed.decode()

    @staticmethod
    async def verify(plain_password: str, hashed_password: str) -> bool:
        """Verifies a plain text password against the hashed password."""
        return await asyncio.to_thread(
            bcrypt.checkpw, plain_password.encode(), hashed_password.encode()
        )
