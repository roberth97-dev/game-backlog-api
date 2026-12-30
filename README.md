# 🎮 Game Backlog API
Descripción general:
API RESTful desarrollada con **FastAPI** y **MongoDB Atlas** para gestionar una biblioteca personal de videojuegos (Backlog), con autenticación de usuarios mediante **JWT** y contraseñas encriptadas.

## 🚀 Tecnologías utilizadas
*  **Python 3.12+**
*  **FastAPI** (Framework web)
*  **Pydantic v2** (Validación de datos)
*  **MongoDB Atlas & PyMongo** (Base de datos NoSQL)
*  **OAuth2 + JWT (`python-jose`) & `passlib[bcrypt]`** (Autenticación y seguridad)

## ⚙️ Instalación y configuración local

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/roberth97-dev/game-backlog-api.git
   cd game-backlog-api
    ```
2. **Crear y activar el entorno virtual:**
    ```bash
    python -m venv venv
    # En Windows (CMD / PowerShell):
    venv\Scripts\activate
    # En Linux / Mac / Git Bash:
    source venv/bin/activate
    ```
3. **Instalar dependencias:**
    ```bash
    pip install -r requirements.txt
    ```
4. **Configurar variables de entorno:**
    Crea un archivo .env en la raíz del proyecto (puedes guiarte del archivo .env.example) con tus credenciales:
    ```env
    MONGO_URI=mongodb+srv://usuario:password@cluster.mongodb.net/?retryWrites=true&w=majority
    SECRET_KEY=tu_clave_secreta_jwt
    ```
5. **Ejecutar el servidor local:**
    ```bash
    uvicorn main:app --reload
    ```
    Una vez iniciado, abre http://127.0.0.1:8000 en tu navegador para probar todos los endpoints desde la documentación interactiva.

## 📌 Endpoints principales
*  **Autenticación (`/auth`)**
    *  `POST /auth/register` — Registro de un nuevo usuario.
    * `POST /auth/login` — Inicio de sesión y generación de token JWT.
* **Videojuegos (`/games`)** *(Requieren Bearer Token)*
   * `GET /games/` — Listar videojuegos del usuario autenticado.
   * `POST /games/` — Registrar un nuevo videojuego.
   * `PUT /games/{id}` — Actualizar estado o puntuación de un videojuego.
   * `DELETE /games/{id}` — Eliminar un videojuego.

## 👤 Autor
Desarrollado por roberth97-dev — https://github.com/roberth97-dev

