from fastapi import FastAPI
from routers import auth, games

app = FastAPI(
    title="Game Backlog API",
    description="API REST para gestionar tu biblioteca personal de videojuegos",
    version="1.0.0"
)

# # Incluir routers
app.include_router(auth.router)
app.include_router(games.router)

@app.get("/", tags=["root"])
async def root():
    return {"message": "Bienvenido a Game Backlog API. Visita /docs para probar los endpoints."}