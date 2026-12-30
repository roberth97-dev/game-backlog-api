from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from db.models.user import UserCreate, UserInDB, UserResponse
from db.client import db_client
from db.schemas.user import user_schema
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
import os
from dotenv import load_dotenv

ALGORITHM = "HS256"

ACCESS_TOKEN_DURATION = 60

# cargar las variables del archivo .env
load_dotenv()

SECRET = os.getenv("SECRET_KEY")
if not SECRET:
    raise ValueError("No se encontró SECRET_KEY en el archivo .env")

oauth2 = OAuth2PasswordBearer(tokenUrl="auth/login")

crypt = CryptContext(schemes=["bcrypt"], deprecated="auto")

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/users", response_model=list[UserResponse])

# buscar usuario
def search_user(filters: dict) -> UserInDB | None:
    user = db_client.users.find_one(filters)

    if user:
        return UserInDB(**user_schema(user))

    return None

# registrar usuario
@router.post("/register", response_model=UserResponse,
             status_code=status.HTTP_201_CREATED)
async def users(user: UserCreate):
    # 1. verificar si ya existe el username o el email
    existing_user = search_user({
        "$or":[{"username": user.username}, {"email": user.email}]
    })
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario o email ya existe"
        )

    # 2. preparar el diccionario para MongoDB (sin password plano, con hashed_password)
    user_dict = user.model_dump()
    user_dict["hashed_password"] = crypt.hash(user.password)
    del user_dict["password"]

    # 3. insertar en MongoDB y recuperar el usuario limpio
    inserted_id = db_client.users.insert_one(user_dict).inserted_id
    new_user = user_schema(db_client.users.find_one({"_id": inserted_id}))

    return UserResponse(**new_user)

# logear usuario
@router.post("/login")
async def login(form: OAuth2PasswordRequestForm = Depends()):
    
    # 1. Buscar usuario en MongoDB por su username
    user = search_user({"username": form.username})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas"
        )

    # 2. Verificar que la contraseña coincida con el hash guardado
    if not crypt.verify(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas"
        )

    # 3. Crear el token JWT con fecha de expiración y el username en "sub"
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_DURATION)
    access_token_payload = {
        "sub": user.username,
        "exp": expire
    }
    access_token = jwt.encode(access_token_payload, SECRET, algorithm=ALGORITHM)

    return {"access_token": access_token, "token_type": "bearer"}

# Dependencia para proteger las futuras rutas de videojuegos
async def get_current_user(token: str = Depends(oauth2)) -> UserInDB:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudieron validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGORITHM])
        username: str | None = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = search_user({"username": username})
    if user is None:
        raise credentials_exception

    return user