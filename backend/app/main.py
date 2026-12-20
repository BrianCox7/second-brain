from fastapi import FastAPI, Response, status
from sqlalchemy.exc import SQLAlchemyError

from app.auth import router as auth_router
from app.db import check_database_connection

app = FastAPI(title="Second Brain API", version="0.1.0")
app.include_router(auth_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/db")
def health_db(response: Response) -> dict[str, str]:
    try:
        check_database_connection()
    except SQLAlchemyError:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "error"}

    response.status_code = status.HTTP_200_OK
    return {"status": "ok"}
