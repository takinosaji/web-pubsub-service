from enum import Enum
from typing import Optional

from pydantic import BaseModel

from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import extensible_model_config


class ErrorCode(Enum):
    HTTP_EXCEPTION = 'HTTP_EXCEPTION'
    MODEL_VALIDATION_FAILED = 'MODEL_VALIDATION_FAILED'


class GenericError(BaseModel):
    model_config = extensible_model_config

    code: ErrorCode | str
    message: str
    inner_error: Optional[dict | str | list]


class KnownHeaders(Enum):
    workflow_id = "X-Workflow-Id"
    request_id = "X-Request-Id"
