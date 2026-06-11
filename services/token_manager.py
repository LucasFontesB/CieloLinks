import time
from core.config import TOKEN_TTL
from core.logger import logger
from db.database import get_connection


def salvar_token(token: str) -> None:
    """Remove o token anterior e salva o novo com o timestamp atual."""
    logger.info("Salvando novo token no banco...")

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM token")
        cursor.execute(
            "INSERT INTO token (token, criado_em) VALUES (?, ?)",
            (token, int(time.time()))
        )
        conn.commit()
        logger.info("Token salvo com sucesso.")


def recuperar_token() -> str | None:
    """
    Retorna o token salvo se ainda estiver dentro do TTL.
    Retorna None se não existir ou estiver expirado.
    """
    logger.debug("Tentando recuperar token do banco...")

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT token, criado_em FROM token LIMIT 1")
        row = cursor.fetchone()

    if not row:
        logger.debug("Nenhum token encontrado no banco.")
        return None

    token, criado_em = row["token"], row["criado_em"]
    idade = int(time.time()) - criado_em
    restante = TOKEN_TTL - idade

    if restante <= 0:
        logger.info(f"Token expirado há {abs(restante)}s. Será necessário gerar um novo.")
        return None

    logger.info(f"Token válido recuperado. Expira em {restante}s.")
    return token


def limpar_token() -> None:
    """Remove o token do banco. Útil para forçar reautenticação."""
    logger.info("Removendo token do banco...")

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM token")
        conn.commit()
        logger.info("Token removido.")