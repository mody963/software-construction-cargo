from fastapi import FastAPI

from api.config.settings import settings
from api.config.logging_config import configure_logging
from api.routes.router import api_router
from api.exceptions.exception_handlers import register_exception_handlers
from api.middleware.logging_middleware import LoggingMiddleware


configure_logging()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.API_VERSION
)

register_exception_handlers(app)

app.add_middleware(LoggingMiddleware)

app.include_router(
    api_router,
    prefix=settings.API_PREFIX
)


@app.get("/")
def root():
    return {"message": f"{settings.APP_NAME} is running"}