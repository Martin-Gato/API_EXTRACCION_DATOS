import os
import sys

from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    sys.exit(
        "Falta SECRET_KEY en el entorno. Copiá .env.example a .env y generá una clave con:\n"
        '  python -c "import secrets; print(secrets.token_hex(32))"'
    )

DATABASE_PATH = os.getenv("DATABASE_PATH", "datos/demo.db")
APIKEYS_PATH = os.getenv("APIKEYS_PATH", "datos/apikeys.json")
