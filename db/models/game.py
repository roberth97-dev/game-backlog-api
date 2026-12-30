from typing import Literal
from pydantic import BaseModel, Field

# 1. Clase base con todos los datos del juego
class GameBase(BaseModel):
    title: str
    platform: str
    status: Literal["pendiente", "jugando", "completado"] = "pendiente"
    rating: int | None = Field(default=None, ge=1, le=10)

# 2. Para crear un juego (hereda todo de GameBase, sin id ni user_id)
class GameCreate(GameBase):
    pass

# 3. Para actualizar un juego (todos los campos son opcionales)
class GameUpdate(GameBase):
    title: str | None = None
    platform: str | None = None
    status: Literal["pendiente", "jugando", "completado"] | None = None
    rating: int | None = Field(default=None, ge=1, le=10)

# 3. para devolver datos al cliente (incluye id y user_id)
class GameResponse(GameBase):
    id: str | None = None
    user_id: str