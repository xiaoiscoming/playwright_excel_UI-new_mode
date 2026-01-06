from playwright.sync_api import Playwright
from .init_browser import init_browser


def vms_login(playwright: Playwright, config_data, auth_file) -> None:
    browser = init_browser(playwright, config_data)
    context = browser.new_context(ignore_https_errors=True)
    page = context.new_page()

    page.goto(f"{config_data['host']}#/login", wait_until='load')
    page.wait_for_timeout(2000)
    page.get_by_placeholder("用户名").fill(config_data['username'])
    page.wait_for_timeout(1000)
    page.get_by_placeholder("密码").fill(str(config_data['password']))
    page.get_by_text("登 录", exact=True).click()
    page.wait_for_timeout(2000)
    context.storage_state(path=auth_file)

    page.close()
    context.close()
    browser.close()
