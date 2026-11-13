"""Identificación del estudiante en cada petición.

Forma principal: el token JWT que entrega el Microservicio Administrativo
en POST /api/v1/auth/login (puerto 8080). El agente lo valida con el MISMO
JWT_SECRET (HS256), así el alumno inicia sesión una sola vez y el token
sirve para ambos microservicios.

    Authorization: Bearer <accessToken>

Respaldo para desarrollo (Insomnia, pruebas): header `X-Estudiante-Id`.
Se desactiva poniendo PERMITIR_HEADER_DEV=false en el .env.
"""
import jwt
from fastapi import Header, HTTPException

from app import config


async def estudiante_actual(
    authorization: str | None = Header(None),
    x_estudiante_id: str | None = Header(None, alias="X-Estudiante-Id"),
) -> str:
    # 1) Token del Microservicio Administrativo
    if authorization:
        if not authorization.lower().startswith("bearer "):
            raise HTTPException(401, "El header Authorization debe ser 'Bearer <token>'")
        if not config.JWT_SECRET:
            raise HTTPException(500, "El agente no tiene JWT_SECRET configurado")
        token = authorization.split(" ", 1)[1].strip()
        try:
            datos = jwt.decode(token, config.JWT_SECRET, algorithms=["HS256"],
                               issuer=config.JWT_ISSUER, options={"require": ["sub", "exp"]})
        except jwt.ExpiredSignatureError:
            raise HTTPException(401, "El token expiró, vuelve a iniciar sesión")
        except jwt.InvalidTokenError:
            raise HTTPException(401, "Token inválido")
        roles = datos.get("roles") or []
        if roles and not set(roles) & {"ESTUDIANTE", "ADMIN"}:
            raise HTTPException(403, "El Tutor IA es solo para estudiantes")
        return str(datos["sub"])  # id de USUARIO

    # 2) Respaldo de desarrollo
    if x_estudiante_id and config.PERMITIR_HEADER_DEV:
        return x_estudiante_id.strip()

    raise HTTPException(401, "Falta el token (Authorization: Bearer ...)")


def perfil_estudiante(id_estudiante: str) -> dict:
    """Simulado. Después: GET al Microservicio Administrativo + caché en Redis."""
    return {"nivel": "básico"}
