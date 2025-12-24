import pytest
from unittest.mock import AsyncMock, MagicMock
from returns.result import Success, Failure
from pydantic import ValidationError

from exdevlab.web_pubsub.service.application_core.message_publishing import publish_web_pubsub_message_async, WebPubSubMessageContext
from exdevlab.web_pubsub.service.application_core.secondary_ports.correlation import CorrelationKey

@pytest.fixture
def mock_logger():
    return MagicMock()

@pytest.fixture
def mock_configuration():
    return MagicMock(service_sid="service-sid")

@pytest.fixture
def mock_async_server():
    return AsyncMock()

@pytest.fixture
def mock_get_correlation_contextvars():
    return MagicMock(return_value={CorrelationKey.WORKFLOW_ID.value: 'workflow-id'})

@pytest.fixture
def mock_test_channel():
    return 'test_channel'

@pytest.fixture
def valid_message_context():
    return WebPubSubMessageContext(type="test_type", message={"snake_key": "snake_value"}, sender_id='service-sid')

@pytest.mark.asyncio
async def test_publish_web_pubsub_message_async_success(mock_logger,
                                                        mock_configuration,
                                                        mock_async_server,
                                                        mock_get_correlation_contextvars,
                                                        mock_test_channel,
                                                        valid_message_context):
    # act
    result = await publish_web_pubsub_message_async(mock_logger,
                                                    mock_configuration,
                                                    mock_async_server,
                                                    mock_get_correlation_contextvars,
                                                    mock_test_channel,
                                                    valid_message_context)

    # assert
    assert isinstance(result, Success)
    mock_async_server.emit.assert_called_once_with(
        valid_message_context.type,
        {
            "snake_key": valid_message_context.message["snake_key"],
            'type__': valid_message_context.type,
            "senderId__": valid_message_context.sender_id,
            'workflowId__': 'workflow-id'
        },
        skip_sid="service-sid",
        namespace="test_channel"
    )
    mock_logger.debug.assert_called_once_with({
        'type': 'WebPubSubMessagePublished',
        'message': 'Web PubSub message published',
        'wsChannel': 'test_channel',
        'wsType': valid_message_context.type,
        'wsMessage': valid_message_context.message
    })

@pytest.mark.asyncio
async def test_publish_web_pubsub_message_async_general_exception(mock_logger,
                                                                  mock_configuration,
                                                                  mock_async_server,
                                                                  mock_get_correlation_contextvars,
                                                                  mock_test_channel,
                                                                  valid_message_context):
    mock_async_server.emit.side_effect = Exception("General error")
    result = await publish_web_pubsub_message_async(mock_logger,
                                                    mock_configuration,
                                                    mock_async_server,
                                                    mock_get_correlation_contextvars,
                                                    mock_test_channel,
                                                    valid_message_context)
    assert isinstance(result, Failure)
    mock_logger.error.assert_not_called()