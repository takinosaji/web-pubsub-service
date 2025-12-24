from fastapi import Response, status, APIRouter, Path
from returns.result import Failure, Success
from starlette.responses import JSONResponse

from exdevlab.web_pubsub.service.application_core.channels.channel_management import WebPubSubChannelNameNormalizer, \
    WebPubSubChannelChecker, WebPubSubChannelCreator
from exdevlab.web_pubsub.service.application_core.message_publishing import WebPubSubMessageAsyncPublisher, \
    WebPubSubMessageContext
from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import model_dump_by_alias

from .endpoint_factory import RestApiEndpointFactory
from ..models import GenericError
from ..models import ErrorCode


def __create_send_message_endpoint(dep_web_pubsub_channel_exists: WebPubSubChannelChecker,
                                   dep_create_new_web_pubsub_channel: WebPubSubChannelCreator,
                                   dep_normalize_web_pubsub_channel_name: WebPubSubChannelNameNormalizer,
                                   dep_publish_message_async: WebPubSubMessageAsyncPublisher,
                                   rest_api_router: APIRouter) -> None:
    @rest_api_router.post('/channels/{channel_name}/send',
                          tags=['publish-messages'],
                          response_description='Send a message to a channel',
                          responses={status.HTTP_200_OK: {'description': 'Message sent'},
                                     status.HTTP_201_CREATED: {'description': 'Channel created and message sent'},
                                     status.HTTP_500_INTERNAL_SERVER_ERROR: {'description': 'Failed to publish message',
                                                                             'model': GenericError},
                                     status.HTTP_422_UNPROCESSABLE_ENTITY: {'description': 'Invalid message format',
                                                                            'model': GenericError}}
                          )
    async def send_message(channel_name: str = Path(description='The name of the channel to send the message to'),
                           message_context: WebPubSubMessageContext = None):
        normalized_channel_name = dep_normalize_web_pubsub_channel_name(channel_name)
        response_code = status.HTTP_200_OK

        if not dep_web_pubsub_channel_exists(normalized_channel_name):
            dep_create_new_web_pubsub_channel(normalized_channel_name)
            response_code = status.HTTP_201_CREATED

        publishing_result = await dep_publish_message_async(normalized_channel_name, message_context)
        match publishing_result:
            case Success(_):
                return Response(status_code=response_code)
            case Failure(exception):
                error_object = GenericError(code=ErrorCode.MODEL_VALIDATION_FAILED,
                                            message='Unexpected error happened while publishing message to the channel',
                                            inner_error=str(exception))
                return JSONResponse(content=model_dump_by_alias(error_object),
                                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
            case _:
                return JSONResponse(content='Unhandled case in send_message workflow',
                                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


create_send_message_endpoint: RestApiEndpointFactory = __create_send_message_endpoint
