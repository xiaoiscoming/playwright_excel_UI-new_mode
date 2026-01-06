import re, pytest
from random import randint
from functools import wraps
from playwright.sync_api import Page
from common import logger, gen_random_value
import datetime
# from datetime import datetime as dt
# import datetime
from datetime import datetime as dt, timedelta

class BaseHandler(object):
    # 上下文暂存数据
    temp_data = {}

    # 操作映射
    operate_map: dict = {
        'select': 'click',
        'input': 'fill'
    }

    def __init__(self, content):
        self.page: Page = content.new_page()

    def sleep(self, **kwargs):
        self.page.wait_for_timeout(randint(1, int(kwargs.get('操作值', 3))) * 1000)


# 格式化运行参数
def format_params(func):
    @wraps(func)
    def wrapper(self, **kwargs):
        if kwargs.get('更新数据', ''):
            parse_data = dict(i.split(':') for i in re.findall(r'{(.*)}', kwargs['更新数据'])[0].split(','))
            for i in re.findall(r'\${(\w+)}', kwargs['定位内容']):
                temp_data = parse_data.get(i, '')
                if temp_data:
                    kwargs['定位内容'] = kwargs['定位内容'].replace('${'+i+'}', str(temp_data))
                else:
                    logger.error(f'定位内容:{i}不存在')
                    pytest.fail(f'定位内容:{i}不存在')

        if kwargs.get('追加定位', ''):
            kwargs['追加定位'] = [item.split(':') for item in kwargs['追加定位'].split('\n')]

        if kwargs.get('操作值', '') and '${' in str(kwargs['操作值']):
            for i in re.findall(r'\${random_(\w+)}', kwargs['操作值']):
                kwargs['操作值'] = kwargs['操作值'].replace('${random_'+i+'}', str(gen_random_value(i)))

            # -----------------mxx新增--------------------------
            # 处理 ${current_datetime} 逻辑
            # ${current_datetime} - 当前时间，格式：2025-12-23 10:51:56
            # ${current_datetime-5m} - 当前时间减去5分钟
            # ${current_datetime+10m} - 当前时间加上10分钟
            # ${current_datetime-30m} - 当前时间减去30分钟
            # 1. 先处理带偏移量的时间变量 ${current_datetime-5m}
            time_offset_pattern = r'\$\{current_datetime([+-]\d+[m])\}'
            for offset_str in re.findall(time_offset_pattern, kwargs['操作值']):
                # 计算偏移量
                offset_minutes = int(offset_str[:-1])  # 去掉'm'转换为整数
                # 计算时间
                target_time = datetime.datetime.now() + datetime.timedelta(minutes=offset_minutes)
                formatted_time = target_time.strftime('%Y-%m-%d %H:%M:%S')
                # 替换
                kwargs['操作值'] = kwargs['操作值'].replace(f'${{current_datetime{offset_str}}}', formatted_time)

            # 2. 处理普通时间变量 ${current_datetime}
            if '${current_datetime}' in kwargs['操作值']:
                current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                kwargs['操作值'] = kwargs['操作值'].replace('${current_datetime}', current_time)

            for i in re.findall(r'\${(\w+)}', kwargs['操作值']):
                temp_data = self.temp_data.get(i, '')
                if temp_data:
                    kwargs['操作值'] = kwargs['操作值'].replace('${' + i + '}', str(temp_data))
                else:
                    logger.error(f'上下文值:{i}不存在')
                    pytest.fail(f'上下文值:{i}不存在')
            # -----------------mxx新增结束--------------------------

            for i in re.findall(r'\${(\w+)}', kwargs['操作值']):
                temp_data = self.temp_data.get(i, '')
                if temp_data:
                    kwargs['操作值'] = kwargs['操作值'].replace('${'+i+'}', str(temp_data))
                else:
                    logger.error(f'上下文值:{i}不存在')
                    pytest.fail(f'上下文值:{i}不存在')
        func(self, **kwargs)
        self.sleep()
    return wrapper
