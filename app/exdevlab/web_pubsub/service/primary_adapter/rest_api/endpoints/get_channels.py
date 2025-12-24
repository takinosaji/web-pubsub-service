from fastapi import APIRouter
from starlette.responses import JSONResponse

from exdevlab.web_pubsub.service.application_core.channels.channel_management import WebPubSubChannelsRetriever
from exdevlab.web_pubsub.service.application_core.channels.channel_models import WebPubSubChannels
from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import model_dump_by_alias
from .endpoint_factory import RestApiEndpointFactory


def __create_get_channels_endpoint(dep_get_web_pubsub_channels: WebPubSubChannelsRetriever,
                                   rest_api_router: APIRouter) -> None:
    @rest_api_router.get('/channels',
                         tags=['channels'],
                         response_description='Get all available channels',
                         response_model=WebPubSubChannels)
    async def get_channels():
        web_pubsub_channels = dep_get_web_pubsub_channels()
        return JSONResponse(model_dump_by_alias(web_pubsub_channels))


create_get_channels_endpoint: RestApiEndpointFactory = __create_get_channels_endpoint
