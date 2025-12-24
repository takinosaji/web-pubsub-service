import pytest
from exdevlab.web_pubsub.service.primary_adapter.adapter_configuration.adapter_min_log_level import \
    resolve_min_log_level_or_default, log_levels
from exdevlab.web_pubsub.service.primary_adapter.adapter_configuration.models import AdapterMinLogLevel


@pytest.mark.parametrize("level_key, expected_context", [
    ('DEBUG', AdapterMinLogLevel(key='DEBUG', value=log_levels['DEBUG'])),
    ('INFO', AdapterMinLogLevel(key='INFO', value=log_levels['INFO'])),
    ('WARNING', AdapterMinLogLevel(key='WARNING', value=log_levels['WARNING'])),
    ('ERROR', AdapterMinLogLevel(key='ERROR', value=log_levels['ERROR'])),
    ('CRITICAL', AdapterMinLogLevel(key='CRITICAL', value=log_levels['CRITICAL'])),
])
def test_resolve_min_log_level_or_default_with_valid_values(level_key, expected_context):
    assert resolve_min_log_level_or_default(level_key) == expected_context


def test_resolve_min_log_level_or_default_with_default_value():
    assert resolve_min_log_level_or_default(None) == AdapterMinLogLevel(key='INFO', value=log_levels['INFO'])


def test_resolve_min_log_level_or_default_with_invalid_value():
    with pytest.raises(ValueError, match='Invalid log level: INVALID'):
        resolve_min_log_level_or_default('INVALID')
