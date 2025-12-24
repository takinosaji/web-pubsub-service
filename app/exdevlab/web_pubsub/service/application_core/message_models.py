from typing import Optional, ClassVar
from pydantic import BaseModel, Field

from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import model_config, extensible_model_config

type MessageSenderSid = str

class WebPubSubMessageContext(BaseModel):
    model_config = model_config
    type: str = Field(..., min_length=1)
    message: dict = Field(...)
    sender_id: Optional[MessageSenderSid] = Field(default=None)

    message_field:ClassVar[str] = 'message'

class WebPubSubMessage(BaseModel):
    model_config = extensible_model_config
    type__: str = Field(..., min_length=1)
    sender_Id__: str = Field(..., min_length=1)
    workflow_Id__: Optional[str] = Field(default=None)

    sender_id_field:ClassVar[str] = 'senderId__'
    workflow_id_field:ClassVar[str] = 'workflowId__'
    type_field:ClassVar[str] = 'type__'