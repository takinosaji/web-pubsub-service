from enum import Enum
from typing import Callable, Any

type CorrelationId = str
type CorrelationContext = dict[CorrelationKey, CorrelationId]
type CorrelationContextBinder = Callable[[CorrelationContext], None]
type CorrelationContextGetter = Callable[[], dict[str, Any]]
type CorrelationContextCleaner = Callable[[], None]


class CorrelationKey(Enum):
    WORKFLOW_ID = 'workflowId'
    REST_API_REQUEST_ID = 'restApiRequestId'
    WS_REQUEST_ID = 'webSocketRequestId'
