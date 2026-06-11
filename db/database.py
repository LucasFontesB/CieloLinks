import sqlite3
from contextlib import contextmanager
from core.config import DB_PATH
from core.logger import logger


@contextmanager
def get_connection():
    """Context manager que garante fechamento da conexão mesmo em caso de erro."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # permite acessar colunas por nome: row["token"]
    try:
        yield conn
    except sqlite3.Error as e:
        conn.rollback()
        logger.error(f"Erro no banco de dados: {e}")
        raise
    finally:
        conn.close()
        logger.debug("Conexão com o banco encerrada.")


def criar_banco() -> None:
    """Cria as tabelas necessárias caso ainda não existam."""
    logger.info("Inicializando banco de dados...")

    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS token (
                id        INTEGER PRIMARY KEY,
                token     TEXT    NOT NULL,
                criado_em INTEGER NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id   INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT    NOT NULL UNIQUE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS historico_links (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                order_number     TEXT,
                nome_produto     TEXT    NOT NULL,
                descricao        TEXT,
                preco            REAL    NOT NULL,
                data_expiracao   TEXT    NOT NULL,
                link             TEXT    NOT NULL,
                criado_por       TEXT,               -- nome do usuário selecionado
                gerado_em        INTEGER NOT NULL    -- timestamp Unix
            )
        """)

        # Migração: adiciona coluna criado_por se o banco já existia sem ela
        try:
            cursor.execute("ALTER TABLE historico_links ADD COLUMN criado_por TEXT")
            logger.info("Migração: coluna 'criado_por' adicionada ao historico_links.")
        except Exception:
            pass  # coluna já existe, ignorar

        conn.commit()
        logger.info("Banco de dados inicializado com sucesso.")


def listar_usuarios() -> list[str]:
    """Retorna a lista de nomes de usuários cadastrados."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT nome FROM usuarios ORDER BY nome")
        return [row["nome"] for row in cursor.fetchall()]


def adicionar_usuario(nome: str) -> bool:
    """
    Cadastra um novo usuário. Retorna True se inserido, False se já existia.
    """
    nome = nome.strip()
    if not nome:
        return False
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO usuarios (nome) VALUES (?)", (nome,))
            conn.commit()
            logger.info(f"Usuário '{nome}' cadastrado.")
            return True
    except Exception:
        logger.warning(f"Usuário '{nome}' já existe ou erro ao cadastrar.")
        return False


def remover_usuario(nome: str) -> None:
    """Remove um usuário pelo nome."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM usuarios WHERE nome = ?", (nome,))
        conn.commit()
        logger.info(f"Usuário '{nome}' removido.")