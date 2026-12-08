"""
/main.py 

Defines the starting point of the FastAPI application. Provides information
about the different routers, exceptions and middlewares involved. 
"""

# Importing the necessary modules 
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

# Importing from local modules 
from core.exceptions import APIException
from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel, APIResponse
from features.router import router
from features.auth.router import auth_router

app = FastAPI(
    title = "Aperio API",
    summary = "Backend of an efficient research platform",
    version = "0.0.1",
    )

# Including the feature routers
app.include_router(auth_router)
app.include_router(router)

@app.exception_handler(APIException)
def handle_exception(request: Request, exception_data: APIException) -> JSONResponse:
    return ResponseModel(
        server_status_code = exception_data.server_status_code,
        request_id = exception_data.request_id or getattr(request.state, "request_id", None) or RequestIDGenerator.generate(request),
        api_url = str(request.url),
        api_data = APIResponse(
            api_status_code = exception_data.api_status_code,
            api_status_message = exception_data.api_status_message,
            data = exception_data.data
        )
    ).to_json_response()

@app.exception_handler(HTTPException)
def handle_http_exception(request: Request, exception_data: HTTPException) -> JSONResponse:
    return ResponseModel(
        server_status_code = exception_data.status_code,
        request_id = getattr(request.state, "request_id", None) or RequestIDGenerator.generate(request),
        api_url = str(request.url),
        api_data = APIResponse(
            api_status_code = exception_data.status_code * 100,
            api_status_message = str(exception_data.detail),
            data = None
        )
    ).to_json_response()
