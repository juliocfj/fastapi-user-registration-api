# API de Cadastro de Usuarios

API simples em Python com FastAPI, SQLite e endpoints `GET`/`POST` para cadastro de usuarios.

## Como rodar

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

A API ficara disponivel em:

- `http://127.0.0.1:8000`
- `http://127.0.0.1:8000/docs`

## Endpoints

### Cadastrar usuario

```http
POST /usuarios
Content-Type: application/json

{
  "name": "Maria Silva",
  "email": "maria@example.com"
}
```

### Listar usuarios

```http
GET /usuarios
```

### Buscar usuario por ID

```http
GET /usuarios/1
```
