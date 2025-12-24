import logging
import signal
import sys
import socketio
import structlog
from hypercorn.asyncio import serve
from returns.result import Success, Failure
from socketio import AsyncServer
from sversion.contracts import Version

from exdevlab.web_pubsub.service.application_core.channels.channel_models import DefaultChannelName
from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import model_dump
from exdevlab.web_pubsub.service.primary_adapter.adapter_configuration.models import AdapterConfiguration
from exdevlab.web_pubsub.service.primary_adapter.rest_api.rest_api_factory import RestApiCreator
from exdevlab.web_pubsub.service.primary_adapter.web_server_config import WebServerConfigurationGetter
from exdevlab.web_pubsub.service.application_core.channels.channel_management import WebPubSubChannelCreator


def __signal_handler(sig,
                     frame):
    sys.exit(0)


def __register_signals(logger_for_signals: structlog.BoundLogger):
    wrapped_handler = lambda sig, frame: __signal_handler(sig,
                                                          frame)
    signal.signal(signal.SIGINT, wrapped_handler)
    signal.signal(signal.SIGTERM, wrapped_handler)

    logger_for_signals.info({'type': 'SignalsRegistered',
                             'message': 'SIGINT and SIGTERM signals registered',
                             'signals': [signal.SIGINT, signal.SIGTERM]})


async def run_async(dep_logger: structlog.BoundLogger,
                    dep_version: Version,
                    dep_configuration: AdapterConfiguration,
                    dep_create_rest_api: RestApiCreator,
                    dep_websocket_api: AsyncServer,
                    dep_create_new_web_pubsub_channel: WebPubSubChannelCreator,
                    dep_get_web_server_configuration: WebServerConfigurationGetter):
    dep_logger.info({'type': 'ServiceStarted',
                     'message': 'EXDEVLAB-WEB-PUBSUB-SERVICE started',
                     'version': dep_version,
                     'configuration': model_dump(dep_configuration)})

    __register_signals(dep_logger)

    rest_api = dep_create_rest_api()
    web_app = socketio.ASGIApp(dep_websocket_api,
                               rest_api,
                               socketio_path=dep_configuration.websocket_configuration.path)

    match dep_create_new_web_pubsub_channel(DefaultChannelName):
        case Success(None):
            logging.basicConfig(level=dep_configuration.runtime_configuration.min_log_level.key)

            config = dep_get_web_server_configuration()
            await serve(web_app, config)

            dep_logger.info({'type': 'ServiceStopped',
                             'message': 'EXDEVLAB-WEB-PUBSUB-SERVICE stopped',
                             'version': dep_version})
        case Failure(e):
            raise e
        case _:
            raise NotImplementedError('Unhandled case in run_async function')
