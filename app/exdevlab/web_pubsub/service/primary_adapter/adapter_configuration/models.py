from typing import Optional

from pydantic import BaseModel

from exdevlab.web_pubsub.service.application_core.message_publishing import PublishingConfiguration
from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import model_config

type AdapterEnvironment = str
type AdapterMinLogLevelValue = int
type AdapterMinLogLevelKey = str


class AdapterMinLogLevel(BaseModel):
    model_config = model_config

    key: AdapterMinLogLevelKey
    value: AdapterMinLogLevelValue


class RuntimeConfiguration(BaseModel):
    model_config = model_config

    environment: AdapterEnvironment
    min_log_level: AdapterMinLogLevel


class WebServerConfiguration(BaseModel):
    model_config = model_config

    host: str
    port: int


class RestApiConfiguration(BaseModel):
    model_config = model_config

    path: str


class SwaggerConfiguration(BaseModel):
    model_config = model_config

    path: str
    title: str


class OpenApiConfiguration(BaseModel):
    model_config = model_config

    path: str


class RedocConfiguration(BaseModel):
    model_config = model_config

    path: str


class WebSocketConfiguration(BaseModel):
    model_config = model_config

    path: str
    cors_allowed_origins: Optional[list[str] | str]
    async_mode: str


class AdapterConfiguration(BaseModel):
    model_config = model_config

    webserver_configuration: WebServerConfiguration
    rest_api_configuration: RestApiConfiguration
    websocket_configuration: WebSocketConfiguration
    swagger_configuration: SwaggerConfiguration
    openapi_configuration: OpenApiConfiguration
    redoc_configuration: RedocConfiguration
    runtime_configuration: RuntimeConfiguration
    publishing_configuration: PublishingConfiguration
