import pytest
import structlog
from structlog.testing import CapturingLogger
from partial_injector.partial_container import Container

@pytest.fixture
def test_container():
    container = Container()

    container.register_instance(structlog.wrap_logger(CapturingLogger()), key=structlog.BoundLogger)

    return container

# def test_can_launch(monkeypatch):
#     main()