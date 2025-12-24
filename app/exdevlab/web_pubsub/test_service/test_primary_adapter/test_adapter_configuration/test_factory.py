import pytest
import structlog
from structlog.testing import CapturingLogger

from exdevlab.web_pubsub.service.primary_adapter.adapter_configuration.models import AdapterConfiguration
from exdevlab.web_pubsub.service.primary_adapter.adapter_configuration.config_factory import create_configuration

@pytest.fixture
def logger():
    return structlog.wrap_logger(CapturingLogger())

@pytest.fixture()
def stub_optional_configuration_with_env_variables(monkeypatch):
    monkeypatch.setenv("REST_API_PATH", "/web-pubsub/api")
    monkeypatch.setenv("WEB_SOCKETS_PATH", "/web-pubsub/socket.io")
    monkeypatch.setenv("WEB_SOCKETS_CORS_ALLOWED_ORIGINS", "*")
    monkeypatch.setenv("SWAGGER_PATH", "/web-pubsub/api/swagger")
    monkeypatch.setenv("OPENAPI_PATH", "/web-pubsub/api/openapi.json")
    monkeypatch.setenv("REDOC_PATH", "/web-pubsub/api/redoc")

    return None

@pytest.fixture()
def stub_mandatory_configuration_with_env_variables(monkeypatch):
    monkeypatch.setenv("WEB_SERVER_HOST", "0.0.0.0")
    monkeypatch.setenv("WEB_SERVER_PORT", "3000")
    monkeypatch.setenv("WEB_SOCKETS_ASYNC_MODE", "asgi")
    monkeypatch.setenv("SWAGGER_TITLE", "Web PubSub API")
    monkeypatch.setenv("PUBLISHING_SERVICE_SID", "service-sid")
    monkeypatch.setenv("EXDEVLAB_WEB_PUBSUB_SERVICE_ENVIRONMENT", "PROD")
    monkeypatch.setenv("MIN_LOG_LEVEL", "DEBUG")

    return None

@pytest.fixture()
def stub_optional_configuration_with_file(monkeypatch, tmp_path):
    config_lines = [
        "REST_API_PATH=/web-pubsub/api\n"
        "WEB_SOCKETS_PATH=/web-pubsub/socket.io\n"
        "WEB_SOCKETS_CORS_ALLOWED_ORIGINS=*\n"
        "SWAGGER_PATH=/web-pubsub/api/swagger\n"
        "OPENAPI_PATH=/web-pubsub/api/openapi.json\n"
        "REDOC_PATH=/web-pubsub/api/redoc\n"
    ]
    stub_mandatory_configuration_with_file_logic(monkeypatch, tmp_path, config_lines)

    return None

@pytest.fixture()
def stub_mandatory_configuration_with_file(monkeypatch, tmp_path):
    config_lines = [
        "WEB_SERVER_HOST=0.0.0.0\n"
        "WEB_SERVER_PORT=3000\n"
        "WEB_SOCKETS_ASYNC_MODE=asgi\n"
        "PUBLISHING_SERVICE_SID=service-sid\n"
        "SWAGGER_TITLE=Web PubSub API\n"
        "EXDEVLAB_WEB_PUBSUB_SERVICE_ENVIRONMENT=PROD\n"
        "MIN_LOG_LEVEL=DEBUG\n"
    ]
    stub_mandatory_configuration_with_file_logic(monkeypatch, tmp_path, config_lines)

def stub_mandatory_configuration_with_file_logic(monkeypatch, tmp_path, config_lines):
    env_file = tmp_path / ".env"

    with open(env_file, 'a') as file:
        for line in config_lines:
            file.write(line)

    monkeypatch.setenv('EXDEVLAB_WEB_PUBSUB_SERVICE_CONFIG_FILE_PATH', str(env_file))

    return None

def test_provide_correct_configuration_with_file_with_arguments(stub_optional_configuration_with_file,
                                                                stub_mandatory_configuration_with_file):
    config = create_configuration('NON-PROD', 'INFO')

    assert isinstance(config, AdapterConfiguration)
    assert config.runtime_configuration.environment == 'NON-PROD'
    assert config.runtime_configuration.min_log_level.key == 'INFO'

def test_provide_correct_full_configuration_with_file_without_arguments(stub_optional_configuration_with_file,
                                                                        stub_mandatory_configuration_with_file):
    config = create_configuration(None, None)

    __assert_full_configuration(config)

def test_provide_correct_mandatory_configuration_with_file_without_arguments(stub_mandatory_configuration_with_file):
    config = create_configuration(None, None)

    __assert_mandatory_configuration(config)

def test_provide_correct_full_configuration_without_file_without_arguments(stub_optional_configuration_with_env_variables,
                                                                           stub_mandatory_configuration_with_env_variables):
    config = create_configuration(None, None)

    __assert_full_configuration(config)

def test_provide_correct_mandatory_configuration_without_file_without_arguments(
        stub_mandatory_configuration_with_env_variables):
    config = create_configuration(None, None)

    __assert_mandatory_configuration(config)

def __assert_full_configuration(config):
    assert isinstance(config, AdapterConfiguration)

    assert config.rest_api_configuration.path == '/web-pubsub/api'
    assert config.websocket_configuration.path == '/web-pubsub/socket.io'
    assert config.websocket_configuration.cors_allowed_origins == ['*']
    assert config.swagger_configuration.path == '/web-pubsub/api/swagger'
    assert config.openapi_configuration.path == '/web-pubsub/api/openapi.json'
    assert config.redoc_configuration.path == '/web-pubsub/api/redoc'

    __assert_base_configuration(config)

def __assert_mandatory_configuration(config):
    assert isinstance(config, AdapterConfiguration)

    assert config.rest_api_configuration.path == '/'
    assert config.websocket_configuration.path == '/socket.io'
    assert config.websocket_configuration.cors_allowed_origins is None
    assert config.swagger_configuration.path == '/swagger'
    assert config.openapi_configuration.path == '/openapi.json'
    assert config.redoc_configuration.path == '/redoc'

    __assert_base_configuration(config)

def __assert_base_configuration(config):
    assert config.webserver_configuration.port == 3000
    assert config.webserver_configuration.host == '0.0.0.0'

    assert config.websocket_configuration.async_mode == 'asgi'
    assert config.publishing_configuration.service_sid == 'service-sid'

    assert config.swagger_configuration.title == 'Web PubSub API'

    assert config.runtime_configuration.environment == 'PROD'
    assert config.runtime_configuration.min_log_level.key == 'DEBUG'