from typing import Any

import structlog
from exdevlab.web_pubsub.service.application_core.secondary_ports.correlation import CorrelationContextCleaner, \
    CorrelationContextBinder, CorrelationContext, CorrelationContextGetter


def __clear_correlation_contextvars() -> None:
    structlog.contextvars.clear_contextvars()
    return None


clear_correlation_contextvars: CorrelationContextCleaner = __clear_correlation_contextvars


def __bind_correlation_contextvars(correlation_context: CorrelationContext) -> None:
    structlog.contextvars.bind_contextvars(**correlation_context)
    return None


bind_correlation_contextvars: CorrelationContextBinder = __bind_correlation_contextvars


def __get_correlation_contextvars() -> dict[str, Any]:
    return structlog.contextvars.get_contextvars()


get_correlation_contextvars: CorrelationContextGetter = __get_correlation_contextvars
