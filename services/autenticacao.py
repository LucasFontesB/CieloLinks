import base64
import os
import requests
from core.config import CIELO_TOKEN_URL
from core.logger import logger
from services.token_manager import recuperar_token, salvar_token


def obter_token_seguro() -> str | None:
    """
    Retorna um token válido — do cache (banco) ou gerando um novo.
    Retorna None se não for possível obter token.
    """
    logger.info("Verificando token em cache...")
    token = recuperar_token()
    if token:
        return token

    logger.info("Token não encontrado ou expirado. Gerando novo token...")
    token = _gerar_token()
    if token:
        salvar_token(token)
        return token

    logger.critical("Não foi possível obter token da Cielo.")
    return None


def _gerar_token() -> str | None:
    """
    Realiza a autenticação na API da Cielo e retorna o access_token.
    Uso interno — consuma via obter_token_seguro().
    """
    client_id = os.getenv("CIELO_CLIENT_ID")
    client_secret = os.getenv("CIELO_CLIENT_SECRET")

    if not client_id or not client_secret:
        logger.critical("CIELO_CLIENT_ID ou CIELO_CLIENT_SECRET não definidos no .env.")
        return None

    credentials = f"{client_id}:{client_secret}"
    encoded = base64.b64encode(credentials.encode()).decode()

    headers = {
        "Authorization": f"Basic {encoded}",
        "Content-Type": "application/x-www-form-urlencoded",
    }

    try:
        response = requests.post(
            CIELO_TOKEN_URL,
            headers=headers,
            data={"grant_type": "client_credentials"},
            timeout=10,
        )
    except requests.exceptions.Timeout:
        logger.error("Timeout ao tentar obter token da Cielo.")
        return None
    except requests.exceptions.ConnectionError:
        logger.error("Erro de conexão ao tentar obter token da Cielo.")
        return None

    if response.status_code in (200, 201):
        token = response.json().get("access_token")
        if token:
            logger.info("Token gerado com sucesso.")
            return token
        logger.error("Resposta OK da Cielo, mas 'access_token' não encontrado no JSON.")
        return None

    logger.error(f"Erro ao gerar token. Status: {response.status_code} | Body: {response.text}")
    return None