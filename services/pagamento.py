import time
import requests
from dataclasses import dataclass
from core.config import CIELO_PRODUCTS_URL, PRODUCT_NAME_PREFIX
from core.logger import logger
from db.database import get_connection
from services.autenticacao import obter_token_seguro


@dataclass
class ResultadoLink:
    sucesso: bool
    link: str = ""
    mensagem: str = ""


def gerar_link(
    order_number: str,
    nome_produto: str,
    descricao: str,
    preco: str,
    data_expiracao: str,
    criado_por: str = "",
) -> ResultadoLink:
    """
    Gera um link de pagamento na Cielo e salva no histórico.
    Retorna um ResultadoLink com sucesso, link e mensagem de erro se houver.
    """
    token = obter_token_seguro()
    if not token:
        return ResultadoLink(
            sucesso=False,
            mensagem="Não foi possível obter o token da Cielo. Verifique as credenciais no .env.",
        )

    preco_centavos = int(round(float(preco.replace(",", ".")) * 100))

    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "content-type": "application/json",
    }

    body = {
        "OrderNumber": order_number,
        "type": "Service",
        "name": PRODUCT_NAME_PREFIX + nome_produto,
        "description": descricao,
        "showDescription": True,
        "price": preco_centavos,
        "expirationDate": data_expiracao,
        "softDescriptor": "hotelaconcheg",
        "maxNumberOfInstallments": 6,
        "quantity": 1,
        "shipping": {
            "type": "WithoutShipping"
        },
    }

    try:
        response = requests.post(
            CIELO_PRODUCTS_URL,
            headers=headers,
            json=body,
            timeout=10,
        )
    except requests.exceptions.Timeout:
        logger.error("Timeout ao tentar gerar link de pagamento.")
        return ResultadoLink(sucesso=False, mensagem="Tempo limite excedido. Tente novamente.")
    except requests.exceptions.ConnectionError:
        logger.error("Erro de conexão ao tentar gerar link de pagamento.")
        return ResultadoLink(sucesso=False, mensagem="Sem conexão com a internet. Verifique sua rede.")

    if response.status_code == 201:
        data = response.json()
        link = data.get("shortUrl", "")

        if not link:
            logger.error("Link não retornado pela Cielo mesmo com status 201.")
            return ResultadoLink(sucesso=False, mensagem="Cielo não retornou o link. Tente novamente.")

        logger.info(f"Link gerado com sucesso por '{criado_por}': {link}")
        _salvar_historico(
            order_number=order_number,
            nome_produto=nome_produto,
            descricao=descricao,
            preco=float(preco.replace(",", ".")),
            data_expiracao=data_expiracao,
            link=link,
            criado_por=criado_por,
        )
        return ResultadoLink(sucesso=True, link=link)

    logger.error(f"Erro ao gerar link. Status: {response.status_code} | Body: {response.text}")
    return ResultadoLink(
        sucesso=False,
        mensagem=f"Erro da Cielo ({response.status_code}). Tente novamente ou contate o suporte.",
    )


def _salvar_historico(
    order_number: str,
    nome_produto: str,
    descricao: str,
    preco: float,
    data_expiracao: str,
    link: str,
    criado_por: str = "",
) -> None:
    """Persiste o link gerado no histórico local."""
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO historico_links
                    (order_number, nome_produto, descricao, preco, data_expiracao, link, criado_por, gerado_em)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (order_number, nome_produto, descricao, preco, data_expiracao, link, criado_por, int(time.time())),
            )
            conn.commit()
            logger.info(f"Link salvo no histórico. Criado por: '{criado_por}'")
    except Exception as e:
        # Falha no histórico não deve impedir o retorno do link ao usuário
        logger.error(f"Erro ao salvar histórico: {e}")