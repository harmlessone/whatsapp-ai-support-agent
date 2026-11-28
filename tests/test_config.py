import pytest

from whatsapp_agent.config import load_settings


def test_defaults_are_safe_for_development():
    settings = load_settings({})
    assert settings.environment == "development"
    assert settings.api_key is None


def test_production_requires_all_long_secrets():
    with pytest.raises(ValueError, match="API_KEY"):
        load_settings({"ENVIRONMENT": "production"})


def test_production_configuration():
    settings = load_settings(
        {
            "ENVIRONMENT": "production",
            "API_KEY": "a" * 32,
            "META_APP_SECRET": "b" * 32,
            "META_VERIFY_TOKEN": "c" * 32,
        }
    )
    assert settings.is_production


@pytest.mark.parametrize(
    "values,match",
    [
        ({"ENVIRONMENT": "other"}, "ENVIRONMENT"),
        ({"RATE_LIMIT_PER_MINUTE": "x"}, "integer"),
        ({"MAX_REQUEST_BYTES": "1"}, "1024"),
    ],
)
def test_invalid_configuration(values, match):
    with pytest.raises(ValueError, match=match):
        load_settings(values)
