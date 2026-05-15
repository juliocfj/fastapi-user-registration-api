from contextlib import asynccontextmanager
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr, Field


DATABASE_PATH = Path("usuarios.db")


class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr


def create_tables() -> None:
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            )
            """
        )


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(
    title="API de Cadastro de Usuarios",
    description="API simples para cadastrar e listar usuarios com FastAPI e SQLite.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/usuarios", response_model=list[UserResponse])
def listar_usuarios():
    with get_connection() as connection:
        users = connection.execute(
            "SELECT id, name, email FROM users ORDER BY id"
        ).fetchall()

    return [dict(user) for user in users]


@app.get("/usuarios/{user_id}", response_model=UserResponse)
def buscar_usuario(user_id: int):
    with get_connection() as connection:
        user = connection.execute(
            "SELECT id, name, email FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario nao encontrado.",
        )

    return dict(user)


@app.post(
    "/usuarios",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_usuario(user_data: UserCreate):
    try:
        with get_connection() as connection:
            cursor = connection.execute(
                "INSERT INTO users (name, email) VALUES (?, ?)",
                (user_data.name, str(user_data.email)),
            )
            user_id = cursor.lastrowid
            user = connection.execute(
                "SELECT id, name, email FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ja existe um usuario cadastrado com este e-mail.",
        ) from exc

    return dict(user)
