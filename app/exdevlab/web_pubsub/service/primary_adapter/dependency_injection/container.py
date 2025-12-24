from partial_injector.partial_container import Container, FromContainer
from socketio import AsyncServer
from structlog import BoundLogger
from sversion.version_file_based import get_version
from sversion.contracts import Version

from exdevlab.web_pubsub.service.primary_adapter.adapter_configuration.config_factory import create_configuration
from exdevlab.web_pubsub.service.primary_adapter.web_app import run_async
from exdevlab.web_pubsub.service.primary_adapter.websockets_factory import create_websockets, WebSocketConfiguration, \
    WebSocketsConfigurationGetter, get_websockets_configuration
from exdevlab.web_pubsub.service.secondary_adapters.structlog.correlation import clear_correlation_contextvars, \
    bind_correlation_contextvars, get_correlation_contextvars
from exdevlab.web_pubsub.service.application_core.secondary_ports.correlation import CorrelationContextCleaner, \
    CorrelationContextBinder, CorrelationContextGetter
from exdevlab.web_pubsub.service.application_core.channels.channel_management import normalize_web_pubsub_channel_name, \
    WebPubSubChannelNameNormalizer, WebPubSubChannelsRetriever, WebPubSubChannelChecker, WebPubSubChannelCreator, \
    get_web_pubsub_channels, web_pubsub_channel_exists, create_new_web_pubsub_channel
from exdevlab.web_pubsub.service.application_core.message_publishing import WebPubSubMessageAsyncPublisher, \
    publish_web_pubsub_message_async, PublishingConfiguration

from ..adapter_configuration.adapter_logging import create_configured_logger
from ..adapter_configuration.models import AdapterConfiguration, WebServerConfiguration, RuntimeConfiguration
from ..rest_api.endpoints.send_message_to_default import create_send_message_to_default_endpoint
from ..web_server_config import get_web_server_configuration, WebServerConfigurationGetter
from ..rest_api.exception_handlers.model_validation_excp_handler import create_model_validation_excp_handler
from ..rest_api.exception_handlers.http_excp_handler import create_http_excp_handler
from ..rest_api.middlewares.correlation_middleware import create_correlation_middleware
from ..rest_api.rest_api_factory import create_rest_api, RestApiCreator
from ..rest_api.endpoints.create_channel import create_add_channel_endpoint
from ..rest_api.endpoints.get_channels import create_get_channels_endpoint
from ..rest_api.endpoints.health import health_endpoint
from ..rest_api.endpoints.endpoint_factory import RestApiEndpointFactory
from ..rest_api.endpoints.send_message import create_send_message_endpoint
from ..rest_api.endpoints.socketio import create_socketio_endpoint
from ..rest_api.exception_handlers.excp_handler_factory import RestApiExceptionHandlerFactory
from ..rest_api.middlewares.middleware_factory import RestApiMiddlewareFactory

def get_container(environment: str | None, min_log_level: str | None):
    container = Container()

    # Primary Adapter
    container.register_instance(run_async)

    container.register_factory(get_version, args=[__file__], key=Version)

    container.register_factory(create_configuration, args=[environment, min_log_level], key=AdapterConfiguration)
    container.register_instance(FromContainer(AdapterConfiguration, lambda conf: conf.webserver_configuration), key=WebServerConfiguration)
    container.register_factory(create_configured_logger, args=[FromContainer(AdapterConfiguration)], key=BoundLogger)

    container.register_instance(FromContainer(AdapterConfiguration, lambda conf: conf.runtime_configuration), key=RuntimeConfiguration)

    container.register_instance(FromContainer(AdapterConfiguration, lambda conf: conf.websocket_configuration), key=WebSocketConfiguration)
    container.register_instance(get_websockets_configuration, key=WebSocketsConfigurationGetter)
    container.register_factory(create_websockets, args=[FromContainer(WebSocketsConfigurationGetter)], key=AsyncServer)

    container.register_instance(create_rest_api, key=RestApiCreator)
    container.register_instance(health_endpoint, key=RestApiEndpointFactory)
    container.register_instance(create_socketio_endpoint, key=RestApiEndpointFactory)
    container.register_instance(create_get_channels_endpoint, key=RestApiEndpointFactory)
    container.register_instance(create_add_channel_endpoint, key=RestApiEndpointFactory)
    container.register_instance(create_send_message_endpoint, key=RestApiEndpointFactory)
    container.register_instance(create_send_message_to_default_endpoint, key=RestApiEndpointFactory)

    container.register_instance(create_model_validation_excp_handler, key=RestApiExceptionHandlerFactory)
    container.register_instance(create_http_excp_handler, key=RestApiExceptionHandlerFactory)

    container.register_instance([create_correlation_middleware], key=list[RestApiMiddlewareFactory], inject_items=True)

    container.register_instance(get_web_server_configuration, key=WebServerConfigurationGetter)

    # Application Core
    container.register_instance(FromContainer(AdapterConfiguration, lambda conf: conf.publishing_configuration), key=PublishingConfiguration)

    container.register_instance(get_web_pubsub_channels, key=WebPubSubChannelsRetriever)
    container.register_instance(web_pubsub_channel_exists, key=WebPubSubChannelChecker)
    container.register_instance(create_new_web_pubsub_channel, key=WebPubSubChannelCreator)

    container.register_instance(normalize_web_pubsub_channel_name, key=WebPubSubChannelNameNormalizer)
    container.register_instance(publish_web_pubsub_message_async, key=WebPubSubMessageAsyncPublisher)

    # Secondary Ports - Secondary Adapters
    container.register_instance(clear_correlation_contextvars, key=CorrelationContextCleaner)
    container.register_instance(bind_correlation_contextvars, key=CorrelationContextBinder)
    container.register_instance(get_correlation_contextvars, key=CorrelationContextGetter)

    container.build()

    return container