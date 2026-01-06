from playwright.sync_api import Playwright


def init_browser(playwright: Playwright, config_data):
    browser = config_data['browser']

    if browser == 'chromium':
        browser = playwright.chromium.launch(headless=config_data['headless'], args=['--start-maximized'])
    elif browser == 'firefox':
        browser = playwright.firefox.launch(headless=config_data['headless'], args=['--start-maximized'])
    else:
        browser = playwright.webkit.launch(headless=config_data['headless'], args=['--start-maximized'])

    return browser
