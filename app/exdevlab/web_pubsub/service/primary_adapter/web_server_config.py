from typing import Callable
from hypercorn import Config

from .adapter_configuration.models import AdapterConfiguration

type WebServerConfigurationGetter = Callable[[], Config]  # TODO: Add railway and proper error handling


def __get_web_server_configuration(dep_configuration: AdapterConfiguration):
    config = Config()
    config.bind = [f"{dep_configuration.webserver_configuration.host}:{dep_configuration.webserver_configuration.port}"]

    return config


get_web_server_configuration: WebServerConfigurationGetter = __get_web_server_configuration
