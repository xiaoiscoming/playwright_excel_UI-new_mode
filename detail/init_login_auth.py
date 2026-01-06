import os
from playwright.sync_api import sync_playwright
from common import base_dir, project_login_map


def init_login_auth(config_data: dict):
    login_info = {}

    for auth in config_data['login_info']:
        account: dict = auth['account']

        auth_file = os.path.join(base_dir, 'auth', f'auth_{account["username"]}.json')
        account['host'] = config_data['host']
        account['headless'] = config_data['headless']
        account['browser'] = config_data['browser']

        times = 3
        while times > 0:
            with sync_playwright() as playwright:
                project_login_map[config_data['project']](playwright, account, auth_file)
                if os.path.getsize(auth_file):
                    login_info[account['username']] = account
                    break
                else:
                    times -= 1
        else:
            raise Exception(f'{config_data["project"]}项目{account["username"]}用户初始化登录获取cookie信息失败')
    else:
        config_data['login_info'] = login_info
