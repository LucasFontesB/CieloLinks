import re
from dataclasses import dataclass
from core.logger import logger


@dataclass
class ResultadoValidacao:
    valido: bool
    mensagem: str = ""


def validar_order_number(order_number: str) -> ResultadoValidacao:
    if not order_number:  # campo opcional
        logger.debug("Order number vazio — campo opcional, ok.")
        return ResultadoValidacao(valido=True)

    if len(order_number) > 20:
        msg = "O número do pedido não pode ter mais que 20 caracteres."
        logger.warning(f"Validação falhou — order_number: {msg}")
        return ResultadoValidacao(valido=False, mensagem=msg)

    if not re.match(r'^[a-zA-Z0-9]+$', order_number):
        msg = "O número do pedido só pode conter letras e números, sem espaços ou símbolos."
        logger.warning(f"Validação falhou — order_number: {msg}")
        return ResultadoValidacao(valido=False, mensagem=msg)

    logger.debug("Order number válido.")
    return ResultadoValidacao(valido=True)


def validar_nome_produto(nome: str) -> ResultadoValidacao:
    if not nome.strip():
        msg = "O nome do produto é obrigatório."
        logger.warning(f"Validação falhou — nome_produto: {msg}")
        return ResultadoValidacao(valido=False, mensagem=msg)

    if len(nome) > 128:
        msg = "O nome do produto não pode ter mais de 128 caracteres."
        logger.warning(f"Validação falhou — nome_produto: {msg}")
        return ResultadoValidacao(valido=False, mensagem=msg)

    logger.debug("Nome do produto válido.")
    return ResultadoValidacao(valido=True)


def validar_descricao(descricao: str) -> ResultadoValidacao:
    if len(descricao) > 256:
        msg = "A descrição não pode ter mais de 256 caracteres."
        logger.warning(f"Validação falhou — descricao: {msg}")
        return ResultadoValidacao(valido=False, mensagem=msg)

    logger.debug("Descrição válida.")
    return ResultadoValidacao(valido=True)


def validar_preco(preco: str) -> ResultadoValidacao:
    preco = preco.strip().replace(',', '.')

    if not preco:
        msg = "O preço é obrigatório."
        logger.warning(f"Validação falhou — preco: {msg}")
        return ResultadoValidacao(valido=False, mensagem=msg)

    try:
        valor = float(preco)
    except ValueError:
        msg = "O preço deve ser um número válido (ex: 150,00)."
        logger.warning(f"Validação falhou — preco: {msg}")
        return ResultadoValidacao(valido=False, mensagem=msg)

    if valor <= 0:
        msg = "O preço deve ser maior que zero."
        logger.warning(f"Validação falhou — preco: {msg}")
        return ResultadoValidacao(valido=False, mensagem=msg)

    if valor > 10_000:
        msg = "O preço não pode exceder R$ 10.000,00."
        logger.warning(f"Validação falhou — preco: {msg}")
        return ResultadoValidacao(valido=False, mensagem=msg)

    logger.debug(f"Preço válido: R$ {valor:.2f}")
    return ResultadoValidacao(valido=True)


def validar_data_expiracao(data: str) -> ResultadoValidacao:
    if not data.strip():
        msg = "A data de expiração é obrigatória."
        logger.warning(f"Validação falhou — expiracao: {msg}")
        return ResultadoValidacao(valido=False, mensagem=msg)

    if not re.match(r'^\d{4}-\d{2}-\d{2}$', data):
        msg = "A data de expiração deve estar no formato AAAA-MM-DD."
        logger.warning(f"Validação falhou — expiracao: {msg}")
        return ResultadoValidacao(valido=False, mensagem=msg)

    logger.debug("Data de expiração válida.")
    return ResultadoValidacao(valido=True)