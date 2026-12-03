import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from api.exceptions.custom_exceptions import AppException

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI):

    @app.exception_handler(AppException)
    async def handle_app_exception(
        request: Request,
        exc: AppException
    ):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message}
        )

    @app.exception_handler(SQLAlchemyError)
    async def handle_database_exception(
        request: Request,
        exc: SQLAlchemyError
    ):
        logger.error(
            "Database error",
            exc_info=exc
        )

        return JSONResponse(
            status_code=500,
            content={"detail": "Database error"}
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(
        request: Request,
        exc: Exception
    ):
        logger.error(
            "Unexpected error",
            exc_info=exc
        )

        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"}
        )