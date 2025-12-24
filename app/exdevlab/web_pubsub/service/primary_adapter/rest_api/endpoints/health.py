from fastapi import APIRouter
from starlette.responses import JSONResponse

from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import model_dump_by_alias
from exdevlab.web_pubsub.service.primary_adapter.adapter_configuration.models import AdapterConfiguration
from .endpoint_factory import RestApiEndpointFactory


def __health_endpoint(dep_configuration: AdapterConfiguration,
                      rest_api_router: APIRouter) -> None:
    @rest_api_router.get('/health',
                         tags=['health'],
                         response_description='Health check endpoint',
                         response_model=AdapterConfiguration)
    async def health_check():
        return JSONResponse(model_dump_by_alias(dep_configuration))


health_endpoint: RestApiEndpointFactory = __health_endpoint
