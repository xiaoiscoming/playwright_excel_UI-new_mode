from os.path import join
from common import base_dir, init_browser
from playwright.sync_api import Playwright


# 初始化浏览器页面
def page_content(playwright: Playwright, config_data: dict):
    browser = init_browser(playwright, config_data)

    return browser.new_context(
        ignore_https_errors=True,
        no_viewport=True,
        storage_state=join(base_dir, 'auth', f'auth_{config_data["username"]}.json'),
        base_url=config_data['host'],
        # record_video_dir=join(base_dir, 'video'),
        # record_video_size={'width': 1280, 'height': 720}
    )
