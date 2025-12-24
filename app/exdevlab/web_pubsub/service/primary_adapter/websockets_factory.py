import logging
from typing import Callable, Any
from socketio import AsyncServer

from exdevlab.web_pubsub.service.primary_adapter.adapter_configuration.models import RuntimeConfiguration, WebSocketConfiguration

type WebSocketsCreator = Callable[[], AsyncServer]  # TODO: Add railway and proper error handling
type WebSocketsConfigurationGetter = Callable[[], dict]  # TODO: Add railway and proper error handling


def __get_websockets_configuration(dep_websocket_configuration: WebSocketConfiguration,
                                   dep_runtime_configuration: RuntimeConfiguration) -> dict:
    config: dict[str, Any] = {
        'async_mode': dep_websocket_configuration.async_mode
    }

    match dep_websocket_configuration.cors_allowed_origins:
        case _ if dep_websocket_configuration.cors_allowed_origins is not None \
                  and len(dep_websocket_configuration.cors_allowed_origins) == 1 \
                  and dep_websocket_configuration.cors_allowed_origins[0] == '*':
            config['cors_allowed_origins'] = dep_websocket_configuration.cors_allowed_origins[0]
        case _ if dep_websocket_configuration.cors_allowed_origins is not None \
                  and len(dep_websocket_configuration.cors_allowed_origins) > 1:
            config['cors_allowed_origins'] = dep_websocket_configuration.cors_allowed_origins

    match dep_runtime_configuration.min_log_level.value:
        case logging.DEBUG:
            config['logger'] = True
            config['engineio_logger'] = True
        case _:
            config['logger'] = False
            config['engineio_logger'] = False

    return config


get_websockets_configuration: WebSocketsConfigurationGetter = __get_websockets_configuration


def __create_websockets(dep_get_websockets_configuration: WebSocketsConfigurationGetter) -> AsyncServer:
    dict_configuration = dep_get_websockets_configuration()
    socketio_server = AsyncServer(**dict_configuration)
    return socketio_server


create_websockets: WebSocketsCreator = __create_websockets
