from fastapi import FastAPI

from api.config.settings import settings
from api.routes.router import api_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.API_VERSION
)

app.include_router(
    api_router,
    prefix=settings.API_PREFIX
)


@app.get("/")
def root():
    return {"message": f"{settings.APP_NAME} is running"}