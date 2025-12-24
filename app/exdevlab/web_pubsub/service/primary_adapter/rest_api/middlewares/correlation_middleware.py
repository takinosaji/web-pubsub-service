from uuid import uuid4

from fastapi import FastAPI
from starlette.requests import Request
from starlette.responses import Response

from exdevlab.web_pubsub.service.application_core.secondary_ports.correlation import CorrelationContextCleaner, \
    CorrelationContextBinder, CorrelationKey
from .middleware_factory import RestApiMiddlewareFactory
from ..models import KnownHeaders


def __create_correlation_middleware(dep_bind_correlation_contextvars: CorrelationContextBinder,
                                    dep_clean_correlation_contextvars: CorrelationContextCleaner,
                                    rest_api: FastAPI) -> None:
    @rest_api.middleware("http")
    async def logging_middleware(request: Request, call_next) -> Response:
        workflow_id = request.headers.get(KnownHeaders.workflow_id.value)
        rest_api_req_id = str(uuid4())

        correlation_vars = {
            CorrelationKey.REST_API_REQUEST_ID.value: rest_api_req_id
        }
        if workflow_id is not None:
            correlation_vars[CorrelationKey.WORKFLOW_ID.value] = workflow_id

        dep_clean_correlation_contextvars()
        dep_bind_correlation_contextvars(correlation_vars)

        response: Response = await call_next(request)

        if workflow_id is not None:
            response.headers[KnownHeaders.workflow_id.value] = workflow_id
        response.headers[KnownHeaders.request_id.value] = rest_api_req_id

        return response


create_correlation_middleware: RestApiMiddlewareFactory = __create_correlation_middleware
