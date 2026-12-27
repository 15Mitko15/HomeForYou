import pytest
from pydantic import ValidationError

from src.config import Settings


@pytest.mark.parametrize("secret", [None, "", "too-short"])
def test_app_refuses_to_start_without_a_strong_secret(
    monkeypatch: pytest.MonkeyPatch, secret: str | None
) -> None:
    if secret is None:
        monkeypatch.delenv("JWT_SECRET")
    else:
        monkeypatch.setenv("JWT_SECRET", secret)

    with pytest.raises(ValidationError, match="jwt_secret"):
        Settings(_env_file=None)  # type: ignore[call-arg]
