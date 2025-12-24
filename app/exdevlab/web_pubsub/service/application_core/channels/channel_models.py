from pydantic import BaseModel

from exdevlab.web_pubsub.service.application_core.secondary_ports.pydantic_models import model_config

type WebPubSubChannelName = str

DefaultChannelName: WebPubSubChannelName = '/'


class WebPubSubChannel(BaseModel):
    model_config = model_config

    name: WebPubSubChannelName


class WebPubSubChannels(BaseModel):
    model_config = model_config

    channels: list[WebPubSubChannel]
