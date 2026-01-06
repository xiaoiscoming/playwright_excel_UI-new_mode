from .get_basedir import base_dir
from .logger_handler import logger
from .login import project_login_map, init_browser
from .random_value import RandomValue
from .time_handler import TimeHandler
from .yaml_handler import YamlHandler
from .send_ding_msg import SendDingMsg
from .gauss_handler import GaussHandler
from .mysql_handler import MysqlHandler
from .jsonpath_handler import parse_jsonpath
from .openpyxl_handler import OpenpyxlHandler


def gen_random_value(name, **kwargs):
    return getattr(RandomValue, name)(**kwargs) if hasattr(RandomValue, name) else ''


db_handler_map: dict = {
    'mysql': MysqlHandler,
    'gauss': GaussHandler
}
