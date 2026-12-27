from typing import Annotated

from pydantic import Field

# IDs are PostgreSQL integers. Anything outside that range cannot exist.
MAX_INTEGER = 2**31 - 1

DbId = Annotated[int, Field(ge=1, le=MAX_INTEGER)]
