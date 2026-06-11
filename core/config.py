import sys
from pathlib import Path
from dotenv import load_dotenv

# Resolve o diretório raiz corretamente tanto em dev quanto em .exe (PyInstaller)
if getattr(sys, 'frozen', False):
    APP_DIR = Path(sys.executable).parent
else:
    APP_DIR = Path(__file__).resolve().parent.parent

DOTENV_PATH = APP_DIR / ".env"
DB_PATH = APP_DIR / "cielo.db"

load_dotenv(DOTENV_PATH)

# Constantes da Cielo
CIELO_TOKEN_URL = "https://cieloecommerce.cielo.com.br/api/public/v2/token"
CIELO_PRODUCTS_URL = "https://cieloecommerce.cielo.com.br/api/public/v1/products/"

# Tempo de validade do token em segundos (20 minutos)
TOKEN_TTL = 1200

# Prefixo fixo do nome do produto
PRODUCT_NAME_PREFIX = "Hospedagem Hotel Aconchego Do Velho Chico - "