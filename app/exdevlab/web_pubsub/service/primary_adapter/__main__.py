import asyncio

import click

from exdevlab.web_pubsub.service.primary_adapter.dependency_injection.container import get_container
from exdevlab.web_pubsub.service.primary_adapter.web_app import run_async

@click.command()
@click.option('--environment', help='Environment to run the application in', default=None)
@click.option('--min-log-level', 'min_log_level', help='Minimal level of logs to capture', default=None)
def cli_handler(environment: str | None,
                min_log_level: str | None):
    container = get_container(environment, min_log_level)
    injected_run_async = container.resolve(run_async)
    asyncio.run(injected_run_async())

if __name__ == '__main__':
    cli_handler()
    # TODO: propagate logs to fastapi and hypercorn from min log level config and forward logs to struct log instead of standard logger