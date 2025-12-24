import traceback

import structlog
from fastapi import FastAPI, Request
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import JSONResponse

from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import model_dump_by_alias

from ..models import GenericError, ErrorCode
from .excp_handler_factory import RestApiExceptionHandlerFactory


def __create_http_excp_handler(dep_logger: structlog.BoundLogger,
                               rest_api: FastAPI) -> None:
    @rest_api.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        message = str(exc.detail)

        dep_logger.error({'type': 'RestApiCallFailed',
                          'message': 'HTTP exception occurred',
                          'error': message})

        error = GenericError(code=f"{ErrorCode.HTTP_EXCEPTION.value}_{exc.status_code}",
                             message=message,
                             inner_error=traceback.format_exc())
        return JSONResponse(model_dump_by_alias(error), status_code=exc.status_code)


create_http_excp_handler: RestApiExceptionHandlerFactory = __create_http_excp_handler
