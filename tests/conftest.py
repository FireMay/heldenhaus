import pytest
@pytest.fixture(autouse=True)
def _an(request):
    if "hass" in request.fixturenames: request.getfixturevalue("enable_custom_integrations")
