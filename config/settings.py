import os
from dotenv import load_dotenv

load_dotenv()

# Configuracion de la base de datos
DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:password@localhost:3306/mybackendproject",
)

# Configuracion de seguridad / JWT
SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-cambiar-en-produccion")
ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
