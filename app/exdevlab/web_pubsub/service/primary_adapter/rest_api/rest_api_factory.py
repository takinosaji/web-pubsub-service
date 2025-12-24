from typing import Callable
from fastapi import FastAPI, APIRouter
from sversion.contracts import Version

from .exception_handlers.excp_handler_factory import RestApiExceptionHandlerFactory
from .endpoints.endpoint_factory import RestApiEndpointFactory
from .middlewares.middleware_factory import RestApiMiddlewareFactory
from ..adapter_configuration.models import AdapterConfiguration

type RestApiCreator = Callable[[], FastAPI]


def __create_rest_api(dep_configuration: AdapterConfiguration,
                      dep_endpoint_factories: list[RestApiEndpointFactory],
                      dep_middleware_factories: list[RestApiMiddlewareFactory],
                      dep_exception_handler_factories: list[RestApiExceptionHandlerFactory],
                      dep_version: Version) -> FastAPI:
    rest_api = FastAPI(docs_url=dep_configuration.swagger_configuration.path,
                       title=dep_configuration.swagger_configuration.title,
                       openapi_url=dep_configuration.openapi_configuration.path,
                       redoc_url=dep_configuration.redoc_configuration.path,
                       version=dep_version)

    api_router = APIRouter(prefix=dep_configuration.rest_api_configuration.path)

    for attach_middleware in dep_middleware_factories:
        attach_middleware(rest_api)

    for attach_exception_handler in dep_exception_handler_factories:
        attach_exception_handler(rest_api)

    for attach_endpoint in dep_endpoint_factories:
        attach_endpoint(api_router)

    rest_api.include_router(api_router)

    return rest_api


create_rest_api: RestApiCreator = __create_rest_api
