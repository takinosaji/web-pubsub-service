from fastapi import Response, status, APIRouter, Path
from returns.result import Failure, Success
from starlette.responses import JSONResponse

from exdevlab.web_pubsub.service.application_core.channels.channel_models import DefaultChannelName
from exdevlab.web_pubsub.service.application_core.message_publishing import WebPubSubMessageAsyncPublisher, \
    WebPubSubMessageContext
from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import model_dump_by_alias

from .endpoint_factory import RestApiEndpointFactory
from ..models import GenericError
from ..models import ErrorCode


def __create_send_message_to_default_endpoint(dep_publish_message_async: WebPubSubMessageAsyncPublisher,
                                              rest_api_router: APIRouter) -> None:
    @rest_api_router.post('/channels/send-to-default',
                          tags=['publish-messages'],
                          response_description="Send a message to a default channel '/'",
                          responses={status.HTTP_200_OK: {'description': 'Message sent'},
                                     status.HTTP_500_INTERNAL_SERVER_ERROR: {'description': 'Failed to publish message',
                                                                             'model': GenericError},
                                     status.HTTP_422_UNPROCESSABLE_ENTITY: {'description': 'Invalid message format',
                                                                            'model': GenericError}}
                          )
    async def send_message_to_default(message_context: WebPubSubMessageContext = None):
        publishing_result = await dep_publish_message_async(DefaultChannelName, message_context)
        match publishing_result:
            case Success(_):
                return Response(status_code=status.HTTP_200_OK)
            case Failure(exception):
                error_object = GenericError(code=ErrorCode.MODEL_VALIDATION_FAILED,
                                            message='Unexpected error happened while publishing message to the channel',
                                            inner_error=str(exception))
                return JSONResponse(content=model_dump_by_alias(error_object),
                                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
            case _:
                return JSONResponse(content='Unhandled case in send_message_to_default workflow',
                                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


create_send_message_to_default_endpoint: RestApiEndpointFactory = __create_send_message_to_default_endpoint
