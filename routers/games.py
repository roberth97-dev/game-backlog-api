from fastapi import APIRouter, status, HTTPException, Depends
from db.models.game import GameResponse, GameCreate, GameBase, GameUpdate
from db.client import db_client
from db.models.user import UserInDB
from db.schemas.game import game_schema, games_schema
from routers.auth import get_current_user
from bson import ObjectId

router = APIRouter(prefix="/games", tags=["games"])

# listar videojuegos del usuario autenticado
@router.get("/", response_model=list[GameResponse])
async def get_my_games(current_user: UserInDB = Depends(get_current_user)):
    # si el token es falso o expiró, el código NUNCA llega hasta aquí.
    # si llega aquí, ya se tiene el ID del usuario en 'current_user.id':
    games = db_client.games.find({"user_id": current_user.id})
    return games_schema(games)

# registrar un videojuego asociado al usuario autenticado
@router.post("/", response_model=GameResponse,
             status_code=status.HTTP_201_CREATED)
async def create_game(game: GameCreate, current_user: UserInDB = Depends(get_current_user)):

    # 1. verificar si ESTE usuario ya tiene registrado ese titulo
    existing_game = search_game({"title": game.title, "user_id": current_user.id})

    if existing_game:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya tienes este juego registrado en tu biblioteca"
        )

    # 2. convertir a diccionario y asignar el dueño del juego
    game_dict = game.model_dump()
    game_dict["user_id"] = current_user.id

    # 3. insertar en MongoDB y recuperar el documento limpio
    inserted_id = db_client.games.insert_one(game_dict).inserted_id
    new_game = game_schema(db_client.games.find_one({"_id": inserted_id}))

    return GameResponse(**new_game)

# buscar un juego en MongoDB y si lo encuentra retornar una instancia de Pydantic
def search_game(filters: dict) -> GameBase | None:
    game = db_client.games.find_one(filters)

    if game:
        return GameBase(**game_schema(game))

    return None

# actualizar videojuego
@router.put("/{id}", response_model=GameResponse,
            status_code=status.HTTP_200_OK)
async def update_game(id: str, game_update: GameUpdate, current_user: UserInDB = Depends(get_current_user)):

    # 1. validar que el ID tenga formato valido de MongoDB
    if not ObjectId.is_valid(id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El ID del videojuego no es válido"
        )

    # extraer solo los campos que el usuario realmente envió
    update_data = game_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se enviaron datos para actualizar"
        )

    # buscar y actualizar SOLO si pertenece al usuario actual
    update_game = db_client.games.find_one_and_update(
        {"_id": ObjectId(id), "user_id": current_user.id},
        {"$set": update_data},
        return_document = True # devuelve el documento ya actualizado
    )

    if not update_game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Videojuego no encontrado en tu biblioteca"
        )

    return GameResponse(**game_schema(update_game))


# eliminar videojuego
@router.delete("/{id}", status_code=status.HTTP_200_OK)
async def delete_game(id: str, current_user: UserInDB = Depends(get_current_user)):

    if not ObjectId.is_valid(id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El ID del videojuego no es válido"
        )
    
    deleted_game = db_client.games.find_one_and_delete({"_id": ObjectId(id), "user_id": current_user.id})

    if not deleted_game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Videojuego no encontrado en tu biblioteca"
        )

    return {"message": "Videojuego eliminado correctamente"}