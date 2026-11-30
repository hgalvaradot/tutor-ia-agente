"""Identificación del estudiante en cada petición.

Forma principal: el access token de Auth0 que manda el frontend. Se valida
igual que en el Microservicio Administrativo: firma RS256 con las llaves
públicas del tenant (JWKS), issuer, audience y rol.

    Authorization: Bearer <accessToken>

Respaldo para desarrollo (Insomnia, pruebas): header `X-Estudiante-Id`.
Se desactiva poniendo PERMITIR_HEADER_DEV=false en el .env.
"""
import jwt
from fastapi import Header, HTTPException

from app import config

# Descarga las llaves públicas al validar el primer token y las guarda en caché.
jwks = jwt.PyJWKClient(config.AUTH0_ISSUER_URI.rstrip("/") + "/.well-known/jwks.json")


def _validar_token(token: str) -> dict:
    try:
        llave = jwks.get_signing_key_from_jwt(token).key
        return jwt.decode(token, llave, algorithms=["RS256"],
                          issuer=config.AUTH0_ISSUER_URI, audience=config.AUTH0_AUDIENCE,
                          options={"require": ["sub", "exp", "iss", "aud"]})
    except jwt.PyJWKClientConnectionError:
        raise HTTPException(503, "No se pudo contactar a Auth0 para validar el token")
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "El token expiró, vuelve a iniciar sesión")
    except jwt.PyJWTError:
        raise HTTPException(401, "Token inválido")


# Es `def` (no `async`) para que la descarga de llaves no bloquee el servidor.
def estudiante_actual(
    authorization: str | None = Header(None),
    x_estudiante_id: str | None = Header(None, alias="X-Estudiante-Id"),
) -> str:
    # 1) Token de Auth0
    if authorization:
        if not authorization.lower().startswith("bearer "):
            raise HTTPException(401, "El header Authorization debe ser 'Bearer <token>'")
        datos = _validar_token(authorization.split(" ", 1)[1].strip())
        roles = datos.get(config.AUTH0_ROLES_CLAIM) or []
        if not {str(r).strip().upper() for r in roles} & {"ESTUDIANTE", "ADMIN"}:
            raise HTTPException(403, "El Tutor IA es solo para estudiantes")
        return datos["sub"]  # identificador de Auth0

    # 2) Respaldo de desarrollo
    if x_estudiante_id and config.PERMITIR_HEADER_DEV:
        return x_estudiante_id.strip()

    raise HTTPException(401, "Falta el token (Authorization: Bearer ...)")


def perfil_estudiante(id_estudiante: str) -> dict:
    """Simulado. Después: GET al Microservicio Administrativo + caché en Redis."""
    return {"nivel": "básico"}
