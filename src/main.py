from fastapi import FastAPI

from core.config import settings
from infrastructure.db.base import Base
from core.database import engine
from api.routes import reports as reports_router


def create_app() -> FastAPI:
    app = FastAPI(title=settings.PROJECT_NAME)

    # Crear tablas (en producción mejor usar Alembic)
    Base.metadata.create_all(bind=engine)

    app.include_router(
        reports_router.router,
        prefix=settings.API_V1_PREFIX,
    )

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8004, reload=True)
