from uuid import uuid4

import structlog
from pydantic import ValidationError
from returns.result import Success, Failure
from socketio import AsyncNamespace

from exdevlab.web_pubsub.service.application_core.secondary_ports.correlation import CorrelationContextBinder, \
    CorrelationContextCleaner, CorrelationKey
from ..message_models import WebPubSubMessage

from ..message_publishing import WebPubSubMessageAsyncPublisher, WebPubSubMessageContext
from ..secondary_ports.pydantic_models import extract_validation_errors


class BroadcastChannel(AsyncNamespace):
    def __init__(self,
                 name: str,
                 dep_logger: structlog.BoundLogger,
                 dep_publish_message_async: WebPubSubMessageAsyncPublisher,
                 dep_bind_correlation_contextvars: CorrelationContextBinder,
                 dep_clean_correlation_contextvars: CorrelationContextCleaner):
        super().__init__(namespace=name)
        self.name = name
        self.logger = dep_logger
        self.publish_message_async = dep_publish_message_async
        self.bind_correlation_contextvars = dep_bind_correlation_contextvars
        self.clean_correlation_contextvars = dep_clean_correlation_contextvars

    async def on_connect(self, sid, environ) -> bool:
        await self.emit('response', {'data': 'Connected'}, room=sid)

        self.logger.debug({'type': 'ClientConnected',
                           'message': "Client connected to channel",
                           'wsSenderId': sid,
                           'wsChannel': self.name})
        return True

    def on_disconnect(self, sid, reason):
        self.logger.debug({'type': 'ClientDisconnected',
                           'message': "Client disconnected from channel",
                           'wsSenderId': sid,
                           'wsChannel': self.name})
        return None

    async def trigger_event(self, event, *args):
        match event:
            case 'connect':
                await self.on_connect(args[0], args[1])
            case 'disconnect':
                self.on_disconnect(args[0], args[1])
            case _:
                await self.on_any(event, args[0], args[1])
        return None

    async def on_any(self, event, sid, data):
        self.logger.debug({'type': 'WebPubSubMessageReceived',
                           'message': "Message received from client",
                           'wsChannel': self.name,
                           'wsSenderId': sid,
                           'wsMessage': data})

        try:
            message_context = WebPubSubMessageContext(type=event,
                                                      message=data,
                                                      sender_id=sid)

            workflow_id = data[WebPubSubMessage.workflow_id_field] if WebPubSubMessage.workflow_id_field in data else None

            self.clean_correlation_contextvars()
            self.bind_correlation_contextvars({
                CorrelationKey.WORKFLOW_ID.value: workflow_id,
                CorrelationKey.WS_REQUEST_ID.value: str(uuid4())
            })

            publishing_result = await self.publish_message_async(self.name,
                                                                 message_context)
            match publishing_result:
                case Success(_):
                    self.logger.debug({'type': 'WebPubSubMessageBroadcasted',
                                       'message': "Message broadcasted to channel",
                                       'wsChannel': self.name,
                                       'wsSenderId': sid,
                                       'wsType': event,
                                       'wsMessage': data})
                case Failure(exception):
                    self.logger.error({'type': 'WebPubSubMessageBroadcastFailed',
                                       'message': "Error occurred while broadcasting message to channel",
                                       'wsChannel': self.name,
                                       'wsSenderId': sid,
                                       'wsType': event,
                                       'wsMessage': data,
                                       'error': str(exception)})
            return None
        except ValidationError as exception:
            errors = extract_validation_errors(exception)

            self.logger.error({'type': 'WSRequestModelValidationFailed',
                               'message': "Web Socket Request body validation failed",
                               'wsChannel': self.name,
                               'wsSenderId': sid,
                               'wsType': event,
                               'wsMessage': data,
                               'error': errors})

        return None
