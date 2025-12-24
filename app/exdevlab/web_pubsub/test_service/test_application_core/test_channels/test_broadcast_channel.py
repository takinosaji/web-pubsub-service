import pytest
from unittest.mock import AsyncMock, MagicMock
from returns.result import Success, Failure

from exdevlab.web_pubsub.service.application_core.channels.broadcast_channel import BroadcastChannel
from exdevlab.web_pubsub.service.application_core.message_models import WebPubSubMessageContext, WebPubSubMessage


@pytest.fixture
def mock_logger():
    return MagicMock()

@pytest.fixture
def mock_publish_message_async():
    return AsyncMock()

@pytest.fixture
def mock_bind_correlation_contextvars():
    return MagicMock()

@pytest.fixture
def mock_clean_correlation_contextvars():
    return MagicMock()

@pytest.fixture
def mock_test_channel():
    return 'test_channel'

@pytest.fixture
def broadcast_channel(mock_logger, mock_test_channel, mock_publish_message_async, mock_bind_correlation_contextvars, mock_clean_correlation_contextvars):
    return BroadcastChannel(
        name=mock_test_channel,
        dep_logger=mock_logger,
        dep_publish_message_async=mock_publish_message_async,
        dep_bind_correlation_contextvars=mock_bind_correlation_contextvars,
        dep_clean_correlation_contextvars=mock_clean_correlation_contextvars
    )

@pytest.mark.asyncio
async def test_on_any_happy_path(broadcast_channel, mock_logger, mock_publish_message_async):
    # Arrange
    event = 'test_event'
    sid = 'test_sid'
    data = {WebPubSubMessage.workflow_id_field: 'workflow-id', 'key': 'value'}
    message = WebPubSubMessageContext(type=event, message=data, sender_id=sid)
    mock_publish_message_async.return_value = Success(None)

    # Act
    await broadcast_channel.on_any(event, sid, data)

    # Assert
    mock_publish_message_async.assert_called_once_with('test_channel', message)
    mock_logger.debug.assert_any_call({
        'type': 'WebPubSubMessageBroadcasted',
        'message': "Message broadcasted to channel",
        'wsChannel': 'test_channel',
        'wsSenderId': sid,
        'wsType': event,
        'wsMessage': data
    })

@pytest.mark.asyncio
async def test_on_any_validation_error_empty_type(broadcast_channel, mock_logger):
    # Arrange
    event = ''
    sid = 'test_sid'
    message = {WebPubSubMessage.workflow_id_field: 'workflow-id', 'key': 'value'}

    # Act
    await broadcast_channel.on_any(event, sid, message)

    # Assert
    mock_logger.error.assert_called_once()
    error_log = mock_logger.error.call_args[0][0]
    assert error_log['type'] == 'WSRequestModelValidationFailed'
    assert error_log['message'] == "Web Socket Request body validation failed"
    assert error_log['wsChannel'] == 'test_channel'
    assert error_log['wsSenderId'] == sid
    assert error_log['wsType'] == event
    assert error_log['wsMessage'] == message
    assert error_log['error'].errors[0]['loc'] == 'type'
    assert error_log['error'].errors[0]['msg'] == 'String should have at least 1 character'

@pytest.mark.asyncio
async def test_on_any_validation_error_missing_message(broadcast_channel, mock_logger):
    # Arrange
    event = 'test_event'
    sid = 'test_sid'
    message = None

    # Act
    await broadcast_channel.on_any(event, sid, message)

    # Assert
    mock_logger.error.assert_called_once()
    error_log = mock_logger.error.call_args[0][0]
    assert error_log['type'] == 'WSRequestModelValidationFailed'
    assert error_log['message'] == "Web Socket Request body validation failed"
    assert error_log['wsChannel'] == 'test_channel'
    assert error_log['wsSenderId'] == sid
    assert error_log['wsType'] == event
    assert error_log['wsMessage'] == message
    assert error_log['error'].errors[0]['loc'] == 'message'
    assert error_log['error'].errors[0]['msg'] == 'Input should be a valid dictionary'

@pytest.mark.asyncio
async def test_on_any_publish_message_async_failure(broadcast_channel, mock_logger, mock_publish_message_async):
    # Arrange
    event = 'test_event'
    sid = 'test_sid'
    message = {WebPubSubMessage.workflow_id_field: 'workflow-id', 'key': 'value'}
    message_context = WebPubSubMessageContext(type=event, message=message, sender_id=sid)
    exception = Exception("Publishing error")
    mock_publish_message_async.return_value = Failure(exception)

    # Act
    await broadcast_channel.on_any(event, sid, message)

    # Assert
    mock_publish_message_async.assert_called_once_with('test_channel', message_context)
    mock_logger.error.assert_called_once()
    error_log = mock_logger.error.call_args[0][0]
    assert error_log['type'] == 'WebPubSubMessageBroadcastFailed'
    assert error_log['message'] == "Error occurred while broadcasting message to channel"
    assert error_log['wsChannel'] == 'test_channel'
    assert error_log['wsSenderId'] == sid
    assert error_log['wsType'] == event
    assert error_log['wsMessage'] == message
    assert error_log['error'] == str(exception)