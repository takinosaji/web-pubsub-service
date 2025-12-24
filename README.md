<!-- omit in toc -->
# Web PubSub Service

Table of Contents

- [Introduction](#introduction)
- [Setting Up Local Development Environment](#setting-up-local-development-environment)
  - [Python Virtual Environment](#python-virtual-environment)
  - [Install project dependencies](#install-project-dependencies)
- [Running Service](#running-service)
  - [Service Configuration](#service-configuration)
    - [Configuration Entries](#configuration-entries)
  - [Starting the Service](#starting-the-service)
- [Testing the Service](#testing-the-service)
  - [Running Python Producer Client](#running-python-producer-client)
  - [Running Python Consumer Client](#running-python-consumer-client)
  - [Running NodeJS Producer Client](#running-nodejs-producer-client)
  - [Running NodeJS Consumer Client](#running-nodejs-consumer-client)
- [Further Reading](#further-reading)

## Introduction

This repository contains everything that is needed to build the Web PubSub Service and run it in Docker container.

## Setting Up Local Development Environment

### Python Virtual Environment

Instantiate Python Virtual Environment using the following command

```cmd
python3 -m venv .venv
```

.venv - is recommended folder to put your virtual environment at the root of the repository.

### Install project dependencies

This repository uses Poetry as a dependency and package management system.

Install poetry into your development environment using any of the approaches, recommended by the official documentation. Make sure that poetry is callable from the command line,

Before executing poetry commands, make sure that the virtual environment is activated.

Then install the dependencies for the web-pubsub-service-primary-adapter package call the following command from the `/app/exdevlab/web_pubsub/service/primary-adapter` directory, where pyproject.toml file is located:

```cmd
poetry install
```

This will install dependencies for all other service packages as well.

To install testing dependencies execute the same command against the pyproject.toml files in the directories that contain test packages.

Alternatively you can install all dependencies in one go by executing `/local-dev/scripts/install-all-dependencies.py` with the path of `/app` directory as an argument.

## Running Service

### Service Configuration

The service requires configuration being setup to run properly. The configuration can be provided via:

- configuration file
- environment variables

The repository already contains the configuration file at _./local-dev/localdev.env_ that you can use. You are free to create your own configuration file in any other place or use pure environment variables.

If you plan to use the file, you must set the path to it into specific environment variable `EXDEVLAB_WEB_PUBSUB_SERVICE_CONFIG_FILE_PATH`. Path can be relative to the directory which is used to invoke the module or script from, or absolute.

#### Configuration Entries

The following example contains all configuration entries, supported by the service, that can be passed as **environment variable** or entry in **.env** file, and example values for them:

> The mandatoriness is depicted by **[m]** (mandatory) or **[o]** (optional) in the beginning of the line. These symbols dont contribute to configuration entry names.

```ini
[m]EXDEVLAB_WEB_PUBSUB_SERVICE_ENVIRONMENT=LOCAL
[m]WEB_SERVER_HOST=0.0.0.0
[m]WEB_SERVER_PORT=3000
[o]REST_API_PATH=/api                             
[o]SWAGGER_PATH=/api/swagger
[o]OPENAPI_PATH=/api/openapi.json
[o]REDOC_PATH=/api/redoc
[m]SWAGGER_TITLE=Web PubSub Service
[o]WEB_SOCKETS_CORS_ALLOWED_ORIGINS=http://localhost:3001,http://localhost:3002
[m]WEB_SOCKETS_ASYNC_MODE=asgi
[m]WEB_SOCKETS_SERVER_SID=web-pubsub-service
[o]WEB_SOCKETS_PATH=/socket.io
[m]MIN_LOG_LEVEL=INFO
```

### Starting the Service

You can run the service

- using predefined run configurations for Visual Studio Code, JebBrains PyCharm
- invoking _service_ module from _./app/exdevlab/wps_ folder by invoking the following command: **python -m service** and passing the command line aruments, supported by the application
- invoking _\_\_main\_\_.py_  from _./app/exdevlab/web_pubsub/service_ folder by invoking the following command: **python _\_\_main\_\__** and passing the command line aruments, supported by the application

## Testing the Service

### Running Python Producer Client

The service repository contains a producer module written in Python that will help you to test your service.

Examine the _./app/exdevlab/web_pubsub/test_clients/producer_client/\_\_main\_\_.py_ for all available run arguments.

Example of run command using started service with default localdev.env

```python
python -m producer_client --url http://localhost:3000 --api-path /api --socketio-endpoint /socket.io --channel /local-test --message-rate-per-sec 10 --duration-sec 60  --workers 2
```

### Running Python Consumer Client

The service repository contains a producer module written in Python that will help you to test your service.

Examine the _./app/exdevlab/web_pubsub/test_clients/consumer_client/\_\_main\_\_.py_ for all available run arguments.

Example of run command using started service with default localdev.env

```python
python -m consumer_client --url http://localhost:3000 --api-path /api --socketio-endpoint /socket.io --channel /test --duration-sec 60 --workers 2
```

### Running NodeJS Producer Client

The service repository contains a producer app written in JavaScript for NodeJS that will help you to test your service.

Examine the _./local-dev/node-producer-client/index.js_ for all available run arguments.

Example of run command using started service with default localdev.env

```node
node index.js http://localhost:3000 /test 10 60 /api /socket.io
```

### Running NodeJS Consumer Client

The service repository contains a consumer app written in JavaScript for NodeJS that will help you to test your service.

Examine the _./local-dev/node-consumer-client/index.js_ for all available run arguments.

Example of run command using started service with default localdev.env

```node
node index.js http://localhost:3000 /test 60 /api /socket.io
```

## Further Reading

Explore the README files of every package that comprises the application to get more information about EXDEVLAB_WEB_PUBSUB_SERVICE:

1. [Primary Adapter](/app/exdevlab/web_pubsub/service/primary_adapter/README.md)
2. [Secondary Ports](/app/exdevlab/web_pubsub/service/application_core/secondary_ports/README.md)
3. [Application Core](/app/exdevlab/web_pubsub/service/application_core/README.md)
4. [Secondary Adapters](/app/exdevlab/web_pubsub/service/secondary_adapters/README.md)
5. [Primary Adapter Tests](/app/exdevlab/web_pubsub/test_service/test_primary_adapter/README.md)
6. [Application Core Tests](/app/exdevlab/web_pubsub/test_service/test_application_core/README.md)
7. [Secondary Adapter Tests](/app/exdevlab/web_pubsub/test_service/test_secondary_adapters/README.md)
8. [Python Producer Client](/app/exdevlab/web_pubsub/test_clients/producer_client/README.md)
9. [Python Consumer Client](/app/exdevlab/web_pubsub/test_clients/consumer_client/README.md)
10. [NodeJS Producer Client](/local-dev/node-producer-client/README.md)
11. [NodeJS Consumer Client](/local-dev/node-consumer-client/README.md)
