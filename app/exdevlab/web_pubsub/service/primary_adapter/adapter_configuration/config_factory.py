from exdevlab.web_pubsub.service.application_core.message_publishing import PublishingConfiguration

if __name__ == "__main__":
    raise RuntimeError("This module should not be run directly")

import os
from typing import Callable, Optional
from decouple import Config, RepositoryEnv, AutoConfig, Csv
from .adapter_logging import get_default_logger
from .models import AdapterConfiguration, RuntimeConfiguration, AdapterMinLogLevel, AdapterMinLogLevelKey, \
    WebSocketConfiguration, WebServerConfiguration, SwaggerConfiguration, AdapterEnvironment, RestApiConfiguration, \
    OpenApiConfiguration, RedocConfiguration
from .adapter_min_log_level import resolve_min_log_level_or_default

__ENVIRONMENT_KEY = 'EXDEVLAB_WEB_PUBSUB_SERVICE_ENVIRONMENT'
__CONFIG_FILE_PATH_KEY = 'EXDEVLAB_WEB_PUBSUB_SERVICE_CONFIG_FILE_PATH'
__MIN_LOG_LEVEL_KEY = 'MIN_LOG_LEVEL'

type ConfigurationFactory = Callable[[AdapterEnvironment, Optional[
    AdapterMinLogLevel]], AdapterConfiguration]  # TODO: Add validation and proper error handling


def __create_configuration(environment_option: Optional[AdapterEnvironment],
                           min_log_level_option: Optional[AdapterMinLogLevelKey]) -> AdapterConfiguration:
    class OptionalCsv(Csv):
        def __call__(self, value):
            if value is None:
                return None
            return super().__call__(value)

    logger = get_default_logger()

    config = AutoConfig()

    file_path = os.getenv(__CONFIG_FILE_PATH_KEY)
    if file_path is not None:
        match os.path.exists(file_path):
            case True:
                config = Config(RepositoryEnv(file_path))
                logger.info({'type': 'ConfigurationFileDetected',
                             'message': 'Configuration file detected',
                             'filePath': file_path})
            case False:
                raise ValueError(f'Configuration file doesnt exist at expected location')

    match environment_option:
        case None:
            environment = config(__ENVIRONMENT_KEY, default='LOCAL')
        case _:
            environment = environment_option

    match min_log_level_option:
        case key if key is not None:
            min_log_level = resolve_min_log_level_or_default(key)
        case _:
            min_log_level = resolve_min_log_level_or_default(config(__MIN_LOG_LEVEL_KEY))

    configuration = AdapterConfiguration(
        webserver_configuration=WebServerConfiguration(
            host=config('WEB_SERVER_HOST'),
            port=config('WEB_SERVER_PORT', cast=int)
        ),
        rest_api_configuration=RestApiConfiguration(
            path=config('REST_API_PATH', default='/')
        ),
        websocket_configuration=WebSocketConfiguration(
            path=config('WEB_SOCKETS_PATH', default='/socket.io'),
            async_mode=config('WEB_SOCKETS_ASYNC_MODE'),
            cors_allowed_origins=config('WEB_SOCKETS_CORS_ALLOWED_ORIGINS', cast=OptionalCsv(), default=None)
        ),
        swagger_configuration=SwaggerConfiguration(
            path=config('SWAGGER_PATH', default='/swagger'),
            title=config('SWAGGER_TITLE')
        ),
        openapi_configuration=OpenApiConfiguration(
            path=config('OPENAPI_PATH', default='/openapi.json')
        ),
        redoc_configuration=RedocConfiguration(
            path=config('REDOC_PATH', default='/redoc')
        ),
        runtime_configuration=RuntimeConfiguration(
            environment=environment,
            min_log_level=min_log_level
        ),
        publishing_configuration=PublishingConfiguration(
            service_sid=config('PUBLISHING_SERVICE_SID')
        )
    )

    return configuration


create_configuration: ConfigurationFactory = __create_configuration
