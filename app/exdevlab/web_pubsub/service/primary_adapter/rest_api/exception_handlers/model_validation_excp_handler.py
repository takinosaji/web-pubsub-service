import structlog
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse

from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import model_dump_by_alias, \
    extract_validation_errors
from .excp_handler_factory import RestApiExceptionHandlerFactory
from ..models import GenericError, ErrorCode


def __create_model_validation_excp_handler(dep_logger: structlog.BoundLogger,
                                           rest_api: FastAPI) -> None:
    @rest_api.exception_handler(RequestValidationError)
    async def validation_exception_handler(request, exc):
        error = extract_validation_errors(exc)

        dep_logger.error({'type': 'RestApiRequestModelValidationFailed',
                          'message': "REST API Request body validation failed",
                          'error': error})

        error = GenericError(code=ErrorCode.MODEL_VALIDATION_FAILED,
                             message="Model Validation failed",
                             inner_error=model_dump_by_alias(error))
        return JSONResponse(model_dump_by_alias(error), status_code=422)


create_model_validation_excp_handler: RestApiExceptionHandlerFactory = __create_model_validation_excp_handler
