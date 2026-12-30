from pydantic import BaseModel, EmailStr

# 1. clase base con los datos comunes
class UserBase(BaseModel):
    username: str
    email: EmailStr

# 2. para recibir datos al registrarse (no lleva id)
class UserCreate(UserBase):
    password: str

# 3. para devolver datos al cliente (sí lleva id, sin contraseña)
class UserResponse(UserBase):
    id: str | None = None

# 4. para manejar el usuario completo dentro del código (con contraseña encriptada)
class UserInDB(UserResponse):
    hashed_password: str