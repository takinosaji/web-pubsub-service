from fastapi import APIRouter
from starlette.responses import Response

from .endpoint_factory import RestApiEndpointFactory
from ...adapter_configuration.models import AdapterConfiguration


def __create_socketio_endpoint(dep_configuration: AdapterConfiguration,
                               rest_api_router: APIRouter) -> None:
    @rest_api_router.get('/read-description-to-connect-to-web-sockets',
                         tags=['web-sockets'],
                         summary='Communicate with WebSocket server',
                         description=f'''
There is no REST API endpoint under this path. We just use this place in the specification to provide 
the information about how to connect to WS part of the service.

The path of socket.io endpoint is: {dep_configuration.websocket_configuration.path}, ignore the {dep_configuration.rest_api_configuration.path} part, which is added
by openapi schema generator.''')
    async def socketio():
        return Response(status_code=200)


create_socketio_endpoint: RestApiEndpointFactory = __create_socketio_endpoint
