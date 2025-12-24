import structlog
from typing import Callable

from returns.result import Success, ResultE, Failure
from socketio import AsyncServer
from spinq import lists

from exdevlab.web_pubsub.service.application_core.secondary_ports.correlation import CorrelationContextBinder, \
    CorrelationContextCleaner

from .channel_models import WebPubSubChannel, WebPubSubChannels
from .broadcast_channel import BroadcastChannel
from ..message_publishing import WebPubSubMessageAsyncPublisher

type WebPubSubChannelNameNormalizer = Callable[[str], str]  # TODO: Add railway and proper error handling
type WebPubSubChannelsRetriever = Callable[[], WebPubSubChannels]  # TODO: Add railway and proper error handling
type WebPubSubChannelChecker = Callable[[str], bool]  # TODO: Add railway and proper error handling
type WebPubSubChannelCreator = Callable[[str], ResultE[None]]


def __normalize_web_pubsub_channel_name(channel_name: str) -> str:
    return channel_name if channel_name[0] == '/' else f'/{channel_name}'


normalize_web_pubsub_channel_name: WebPubSubChannelNameNormalizer = __normalize_web_pubsub_channel_name


def __get_web_pubsub_channels(dep_socketio_server: AsyncServer):
    all_names = dep_socketio_server.namespace_handlers.keys()
    sorted_names = sorted(all_names)
    all_channels = lists.select_(sorted_names, lambda name: WebPubSubChannel(name=name))

    return WebPubSubChannels(channels=all_channels)


get_web_pubsub_channels: WebPubSubChannelsRetriever = __get_web_pubsub_channels


def __web_pubsub_channel_exists(dep_socketio_server: AsyncServer,
                                name: str):
    return name in dep_socketio_server.namespace_handlers.keys()


web_pubsub_channel_exists: WebPubSubChannelChecker = __web_pubsub_channel_exists


def __create_new_web_pubsub_channel(dep_socketio_server: AsyncServer,
                                    dep_logger: structlog.BoundLogger,
                                    dep_socketio_namespace_exists: WebPubSubChannelChecker,
                                    dep_publish_message_async: WebPubSubMessageAsyncPublisher,
                                    dep_bind_correlation_contextvars: CorrelationContextBinder,
                                    dep_clean_correlation_contextvars: CorrelationContextCleaner,
                                    name: str):
    if dep_socketio_namespace_exists(name):
        raise ValueError(f"Channel '{name}' already exists")

    try:
        dep_socketio_server.register_namespace(BroadcastChannel(name,
                                                                dep_logger,
                                                                dep_publish_message_async,
                                                                dep_bind_correlation_contextvars,
                                                                dep_clean_correlation_contextvars))
        dep_logger.info({'type': 'ChannelCreated',
                         'message': "Channel created",
                         'namespace': name})
        return Success(None)
    except Exception as e:
        dep_logger.error({'type': 'ChannelCreationFailed',
                          'message': "Channel creation failed",
                          'namespace': name,
                          'error': str(e)})
        return Failure(e)


create_new_web_pubsub_channel: WebPubSubChannelCreator = __create_new_web_pubsub_channel
