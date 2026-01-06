import pytest
from playwright.sync_api import Playwright
from detail import page_content


@pytest.fixture(scope="session", autouse=True)
def get_context(playwright: Playwright, request):
    login_info: dict = request.session.config_data['login_info']

    contexts = {key: page_content(playwright, config_data) for key, config_data in login_info.items()}
    request.session.context = contexts

    yield contexts

    for _, context in contexts.items():
        context.close()
