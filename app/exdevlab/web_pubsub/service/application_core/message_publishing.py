import structlog
from typing import Callable, Awaitable
from pydantic import BaseModel
from returns.future import FutureResultE
from returns.result import ResultE, Success, Failure
from socketio import AsyncServer

from exdevlab.web_pubsub.service.application_core.secondary_ports.correlation import CorrelationContextGetter, CorrelationKey
from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import model_config

from .channels.channel_models import WebPubSubChannelName
from .message_models import WebPubSubMessageContext, WebPubSubMessage
from .secondary_ports.pydantic_models import model_dump_by_alias


class PublishingConfiguration(BaseModel):
    model_config = model_config

    service_sid: str


type WebPubSubMessageAsyncPublisher = Callable[
    [WebPubSubChannelName, WebPubSubMessageContext], FutureResultE[None]]


async def __publish_web_pubsub_message_async(dep_logger: structlog.BoundLogger,
                                             dep_configuration: PublishingConfiguration,
                                             dep_web_pubsub_api: AsyncServer,
                                             dep_get_correlation_contextvars: CorrelationContextGetter,
                                             channel_name: WebPubSubChannelName,
                                             message_context: WebPubSubMessageContext) -> ResultE[None]:
    try:
        message_context.message[WebPubSubMessage.type_field] = message_context.type
        message_context.message[
            WebPubSubMessage.sender_id_field] = message_context.sender_id or dep_configuration.service_sid
        message_context.message[WebPubSubMessage.workflow_id_field] = dep_get_correlation_contextvars().get(
            CorrelationKey.WORKFLOW_ID.value)

        dumped_context = model_dump_by_alias(message_context)
        message = WebPubSubMessage(**dumped_context[WebPubSubMessageContext.message_field])
        dumped_message = model_dump_by_alias(message)

        await dep_web_pubsub_api.emit(dumped_message[WebPubSubMessage.type_field],
                                      dumped_message,
                                      skip_sid=dumped_message[WebPubSubMessage.sender_id_field],
                                      namespace=channel_name)

        dep_logger.debug({'type': 'WebPubSubMessagePublished',
                          'message': 'Web PubSub message published',
                          'wsChannel': channel_name,
                          'wsType': dumped_message[WebPubSubMessage.type_field],
                          'wsMessage': dumped_message})

        return Success(None)
    except Exception as e:
        return Failure(e)


publish_web_pubsub_message_async: WebPubSubMessageAsyncPublisher = __publish_web_pubsub_message_async
