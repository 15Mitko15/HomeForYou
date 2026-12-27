"""A class for hashing data"""

import bcrypt


class Hash:
    """Hash and verify"""

    @staticmethod
    def hash(password: str) -> str:
        """Hashes a plain text password."""
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    @staticmethod
    def verify(plain_password: str, hashed_password: str) -> bool:
        """Verifies a plain text password against the hashed password."""
        return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())
