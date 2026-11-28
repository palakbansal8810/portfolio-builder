from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError


class HttpError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(HttpError)
    async def _http(_req: Request, exc: HttpError):
        return JSONResponse({"error": exc.message}, status_code=exc.status)

    @app.exception_handler(RequestValidationError)
    async def _req_validation(_req: Request, exc: RequestValidationError):
        return JSONResponse({"error": "Invalid request data.", "details": exc.errors(include_url=False, include_context=False, include_input=False)}, status_code=400)

    @app.exception_handler(ValidationError)
    async def _validation(_req: Request, exc: ValidationError):
        return JSONResponse({"error": "Invalid request data.", "details": exc.errors(include_url=False, include_context=False, include_input=False)}, status_code=400)

    @app.exception_handler(Exception)
    async def _any(_req: Request, exc: Exception):
        print(f"Unhandled error: {exc!r}")
        return JSONResponse({"error": "Something went wrong on the server."}, status_code=500)
