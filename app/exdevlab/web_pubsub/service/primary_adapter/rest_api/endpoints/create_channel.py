from fastapi import APIRouter, Path, status, Response
from returns.result import Success, Failure

from exdevlab.web_pubsub.service.application_core.channels.channel_management import WebPubSubChannelChecker, \
    WebPubSubChannelCreator, WebPubSubChannelNameNormalizer
from .endpoint_factory import RestApiEndpointFactory
from ..models import GenericError

def __create_add_channel_endpoint(dep_web_pubsub_channel_exists: WebPubSubChannelChecker,
                                  dep_create_new_web_pubsub_channel: WebPubSubChannelCreator,
                                  dep_normalize_web_pubsub_channel_name: WebPubSubChannelNameNormalizer,
                                  rest_api_router: APIRouter) -> None:
    @rest_api_router.put('/channels/{channel_name}',
                         tags=['manage-channels'],
                         response_description='Add a new channel',
                         responses={status.HTTP_201_CREATED: {'description': 'Channel added', 'model': None},
                                    status.HTTP_304_NOT_MODIFIED: {'description': 'Channel already exists', 'model': None},
                                    status.HTTP_422_UNPROCESSABLE_ENTITY: {'description': 'Generic Error Response', 'model': GenericError},
                                    status.HTTP_500_INTERNAL_SERVER_ERROR: {'description': 'Internal Server Error', 'model': GenericError}},
                         )
    async def create_channel(channel_name: str = Path(description='The name of the channel to create')):
        normalized_name = dep_normalize_web_pubsub_channel_name(channel_name)
        if dep_web_pubsub_channel_exists(normalized_name):
            return Response(status_code=status.HTTP_304_NOT_MODIFIED,
                            content=None)
        else:
            match dep_create_new_web_pubsub_channel(normalized_name):
                case Success(None):
                    return Response(status_code=status.HTTP_201_CREATED,
                                    content=None)
                case Failure(e):
                    return Response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                    content=e)
                case _:
                    return Response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                                    content='Unhandled case in create_channel workflow')


create_add_channel_endpoint: RestApiEndpointFactory = __create_add_channel_endpoint