from .vms_login import vms_login
from .init_browser import init_browser


# 项目登录映射, 用于框架初始化
project_login_map: dict = {
    'vms': vms_login,
    'prs': '',
    'xsiem': ''
}