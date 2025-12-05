from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    PROJECT_NAME: str = "report-service"
    API_V1_PREFIX: str = "/api/v1"

    # Base de datos (PostgreSQL por ejemplo)
    DATABASE_URL: str = Field("postgresql+psycopg2://report_user:report_password@localhost:5434/report_db",env="DATABASE_URL")



    # JWT / IAM
    IAM_PUBLIC_KEY: str = Field("""-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAnVuq6l54dUr7dOAq9MSs
+KrUNJ+wtnQInZKcMUf7GpLB0zBUNOaOnalvUXyE5vPQvPEhehXCElv0ZN/cGUuX
371dvJxI0/kyfqxNLyedcEqCir/5sSZO56u/mQRPy0HhmpyYJNyZugMoCfONsfRE
AhdUmoLwp9kQ1MvbuIYqlhzt48Ob/CXLILOV2VStYyabUBZmW604XmxXs7DmKqXO
nJ53gnKAidoWhwpMDT+9vQj6jKVJY/4AMkhXI30tDYqLinSqj4zlPfgMeN6fjnD6
jVg6HbDPnbDWUXHyVlvpTBoEXE2jgzHBEOyTLbZ3LQq8nJ/99B4MZu0bhptsykiG
pwIDAQAB
-----END PUBLIC KEY-----""",env="IAM_PUBLIC_KEY")  # PEM string
    JWT_ALGORITHM: str = Field("RS256", env="JWT_ALGORITHM")
    JWT_ISSUER: str | None = Field(None, env="JWT_ISSUER")
    JWT_AUDIENCE: str | None = Field(None, env="JWT_AUDIENCE")

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
