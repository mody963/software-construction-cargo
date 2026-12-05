import logging
import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware # starlette zit in de venv en houdt de versie bij. 

# Hiermee wordt straks bij iedere normaal afgehandelde request automatisch bijgehouden 
# welke HTTP-methode is gebruikt, welk endpoint is aangeroepen, 
# welke statuscode is teruggegeven en hoe lang de request duurde. ingebouwde info van de fast api is dit ook. 
logger = logging.getLogger("cargohub")


class LoggingMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()

        response = await call_next(request)

        duration = time.perf_counter() - start

        logger.info(
            "%s %s | Status: %s | Duration: %.3fs",
            request.method,
            request.url.path,
            response.status_code,
            duration
        )

        return response