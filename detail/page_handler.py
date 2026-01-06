import pytest
from urllib.parse import urlparse
from common import logger
from .db_handler import DBHandler
from .base_handler import format_params
from .request_handler import RequestHandler
import re
from datetime import datetime



class PageHandler(DBHandler, RequestHandler):
    def __init__(self, content):
        super(PageHandler, self).__init__(content)

    @format_params
    def navigate(self, **kwargs):
        try:
            self.page.goto(kwargs['操作值'], wait_until='load')
        except Exception as e:
            logger.error(f'playwright导航到{kwargs["操作值"]}失败')
            pytest.fail(f'playwright导航到{kwargs["操作值"]}失败')

    @format_params
    def by_role(self, **kwargs):
        try:
            if kwargs['定位名称']:
                locator = self.page.get_by_role(kwargs['定位内容'], name=kwargs['定位名称'], exact=True)
            elif kwargs['操作值']:
                locator = self.page.get_by_role(kwargs['定位内容'], name=str(kwargs['操作值']), exact=True)
                kwargs['操作值'] = None
            else:
                locator = self.page.get_by_role(kwargs['定位内容'], exact=True)
            self.locator_handler(locator, **kwargs)
        except Exception as e:
            logger.error(e)
            pytest.fail(e)

    @format_params
    def by_text(self, **kwargs):
        try:
            if kwargs['定位内容']:
                locator = self.page.get_by_text(kwargs['定位内容'], exact=True)
            else:
                locator = self.page.get_by_text(kwargs['操作值'], exact=True)
                kwargs['操作值'] = None
            append_locator = kwargs['追加定位']
            if append_locator:
                for item in append_locator:
                    if item[0].strip() == 'nth':
                        locator = locator.nth(int(item[1].strip()))
                    elif item[0].strip() == 'first':
                        locator = locator.first
            self.locator_handler(locator, **kwargs)
        except Exception as e:
            logger.error(e)
            pytest.fail(e)

    @format_params
    def by_placeholder(self, **kwargs):
        try:
            locator = self.page.get_by_placeholder(kwargs['定位内容'], exact=True)
            self.locator_handler(locator, **kwargs)
        except Exception as e:
            logger.error(e)
            pytest.fail(e)

    @format_params
    def by_locator(self, **kwargs):
        try:
            locator = self.page.locator(kwargs['定位内容'])
            append_locator = kwargs['追加定位']
            if append_locator:
                for item in append_locator:
                    if item[0].strip() == 'first':
                        locator = locator.first
            self.locator_handler(locator, **kwargs)
        except Exception as e:
            logger.error(e)
            pytest.fail(e)

    @format_params
    def by_label(self, **kwargs):
        try:
            locator = self.page.get_by_label(str(kwargs['操作值']), exact=True)
            kwargs['操作值'] = None
            self.locator_handler(locator, **kwargs)
        except Exception as e:
            logger.error(e)
            pytest.fail(e)

    @format_params
    def by_title(self, **kwargs):
        try:
            locator = self.page.get_by_title(kwargs['操作值'], exact=True)
            kwargs['操作值'] = None
            self.locator_handler(locator, **kwargs)
        except Exception as e:
            logger.error(e)
            pytest.fail(e)

    def select_option(self, **kwargs):
        # 点击激活下拉框
        getattr(kwargs['locator'], 'click')()
        self.sleep()

        # 选择下拉选项
        try:
            try:
                # 优先尝试下拉框有option值, 使用role方式定位
                self.page.get_by_role('option', name=str(kwargs['操作值']), exact=True).wait_for(timeout=5000)
                self.page.get_by_role('option', name=str(kwargs['操作值']), exact=True).click()
            except Exception as e:
                self.page.get_by_text(kwargs['操作值'], exact=True).wait_for(timeout=5000)
                self.page.get_by_text(kwargs['操作值'], exact=True).click()
        except Exception as e:
            logger.error(e)
            pytest.fail(e)
        else:
            self.sleep()

    def locator_handler(self, locator, **kwargs):
        # 高亮显示定位元素
        locator.highlight()

        operate = kwargs.get('操作', '')
        if operate:
            # 替换操作值
            new_operate = self.operate_map.get(operate, '')
            if new_operate:
                if operate == 'select':
                    # 单选、复选
                    if locator.get_attribute('type') in ['radio', 'checkbox']:
                        if kwargs['操作值']:
                            return getattr(locator, new_operate)(str(kwargs['操作值']))
                        else:
                            return getattr(locator, new_operate)()
                    else:
                        # 下拉列表特殊处理
                        kwargs['locator'] = locator
                        self.select_option(**kwargs)
                elif operate == 'input':
                    if hasattr(locator, new_operate):
                        if kwargs['操作值']:
                            return getattr(locator, new_operate)(str(kwargs['操作值']))
                        else:
                            return getattr(locator, new_operate)()
            else:
                if hasattr(locator, operate):
                    if kwargs['操作值']:
                        return getattr(locator, operate)(str(kwargs['操作值']))
                    else:
                        return getattr(locator, operate)()
                elif hasattr(self, operate):
                    kwargs['locator'] = locator
                    return getattr(self, operate)(**kwargs)
        else:
            logger.error('操作值为空,请确认!')
            pytest.fail('操作值为空,请确认!')

    @format_params
    def new_page(self, **kwargs):
        self.page = self.page.context.pages[-1]

    @format_params
    def get_value(self, **kwargs):
        try:
            self.temp_data[kwargs['操作值']] = kwargs['locator'].inner_text()
        except Exception as e:
            logger.error(e)
            pytest.fail(e)

    @format_params
    def assert_value(self, **kwargs):
        operate, locator = kwargs['操作值'], kwargs.get('locator', '') # 预期值和页面元素定位器
        # 如果有定位器，验证页面元素文本
        if locator:
            # 获取元素得实际文本信息
            if operate:
                result = locator.inner_text()
            else:
                result = locator.inner_text()
        # 如果没有定位器
        else:
            # 判断operate是否是url
            url_parse = urlparse(operate)
            # 校验操作值是url
            if all([url_parse.scheme, url_parse.netloc]):
                result = self.page.url  # 获取当前页面url
            else:
                result = self.page.title() # 获取页面标题
        # 比较预期值和实际值
        if not operate == result:
            # 记录日志并让测试失败
            logger.error(f'数据校验失败, 预期值:{operate}, 实际值:{result}')
            pytest.fail(f'数据校验失败, 预期值:{operate}, 实际值:{result}')

    # mxx20260105
    # 验证value值为日期格式时，短时间内是否有告警
    @format_params
    def assert_dateValidity(self, **kwargs):
        operate, locator = kwargs['操作值'], kwargs.get('locator', '')
        date_format = kwargs.get('date_format', None)  # 可选：指定日期格式

        # 获取实际值
        if locator:
            # 获取元素的实际文本信息
            if operate:
                result = locator.inner_text()
            else:
                result = locator.inner_text()
        else:
            # 判断operate是否是url
            url_parse = urlparse(operate)
            # 校验操作值是url
            if all([url_parse.scheme, url_parse.netloc]):
                result = self.page.url  # 获取当前页面url
            else:
                result = self.page.title()  # 获取页面标题

        # 清理实际值和预期值的空白字符
        operate_str = str(operate).strip() if operate else ""
        result_str = str(result).strip() if result else ""

        # 判断是否是日期格式并进行比较
        if self._is_date_string(operate_str, date_format) and self._is_date_string(result_str, date_format):
            # 两个都是日期格式，进行日期比较
            operate_date = self._parse_date(operate_str, date_format)
            result_date = self._parse_date(result_str, date_format)

            if operate_date is None or result_date is None:
                # 如果解析失败，退回到字符串比较
                self._fail_if_not_equal(operate_str, result_str, "日期解析失败，进行字符串比较")
                return

            # 日期比较逻辑：实际值大于或等于预期值时通过
            if result_date >= operate_date:
                logger.info(f'日期校验通过: 预期日期≤{operate_date}, 实际日期={result_date}')
            else:
                logger.error(f'日期校验失败: 预期日期≤{operate_date}, 实际日期={result_date} (实际日期早于预期)')
                pytest.fail(f'日期校验失败: 预期日期≤{operate_date}, 实际日期={result_date} (实际日期早于预期)')
        else:
            # 不是日期格式，进行原始的字符串相等比较
            self._fail_if_not_equal(operate_str, result_str, "数据校验失败")

    # mxx20260105
    # 判断字符串是否是日期格式
    def _is_date_string(self, text, date_format=None):
        """
        判断字符串是否是日期格式
        """
        if not text:
            return False

        # 如果提供了明确的日期格式，直接尝试解析
        if date_format:
            try:
                datetime.strptime(text, date_format)
                return True
            except (ValueError, TypeError):
                return False

        # 常见的日期格式正则表达式
        date_patterns = [
            # yyyy-MM-dd 格式
            r'^\d{4}-\d{1,2}-\d{1,2}$',
            # yyyy/MM/dd 格式
            r'^\d{4}/\d{1,2}/\d{1,2}$',
            # yyyy.MM.dd 格式
            r'^\d{4}\.\d{1,2}\.\d{1,2}$',
            # yyyy年MM月dd日 格式
            r'^\d{4}年\d{1,2}月\d{1,2}日$',
            # MM/dd/yyyy 格式
            r'^\d{1,2}/\d{1,2}/\d{4}$',
            # dd-MM-yyyy 格式
            r'^\d{1,2}-\d{1,2}-\d{4}$',
            # 带时间的格式 yyyy-MM-dd HH:mm:ss
            r'^\d{4}-\d{1,2}-\d{1,2} \d{1,2}:\d{1,2}:\d{1,2}$',
            # 带时间的格式 yyyy/MM/dd HH:mm:ss
            r'^\d{4}/\d{1,2}/\d{1,2} \d{1,2}:\d{1,2}:\d{1,2}$',
            # 时间戳格式（10位或13位）
            r'^\d{10}$|^\d{13}$',
        ]

        for pattern in date_patterns:
            if re.match(pattern, text):
                return True

        return False

    # mxx20260105
    #解析日期字符串为datetime对象
    def _parse_date(self, date_str, date_format=None):
        """
        解析日期字符串为datetime对象
        """
        if not date_str:
            return None

        # 如果提供了明确的日期格式
        if date_format:
            try:
                return datetime.strptime(date_str, date_format)
            except (ValueError, TypeError):
                pass

        # 尝试常见格式解析
        common_formats = [
            '%Y-%m-%d',
            '%Y/%m/%d',
            '%Y.%m.%d',
            '%Y年%m月%d日',
            '%m/%d/%Y',
            '%d-%m-%Y',
            '%Y-%m-%d %H:%M:%S',
            '%Y/%m/%d %H:%M:%S',
        ]

        for fmt in common_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except (ValueError, TypeError):
                continue

        # 尝试解析时间戳
        if date_str.isdigit():
            timestamp = int(date_str)
            # 如果是10位时间戳（秒级）
            if 1000000000 <= timestamp <= 9999999999:
                return datetime.fromtimestamp(timestamp)
            # 如果是13位时间戳（毫秒级）
            elif 1000000000000 <= timestamp <= 9999999999999:
                return datetime.fromtimestamp(timestamp / 1000)

        return None

    # mxx20260105
    # 通用失败处理：如果实际值不等于预期值则失败
    def _fail_if_not_equal(self, expected, actual, error_msg_prefix):
        """
        通用失败处理：如果实际值不等于预期值则失败
        """
        if not expected == actual:
            logger.error(f'{error_msg_prefix}, 预期值:{expected}, 实际值:{actual}')
            pytest.fail(f'{error_msg_prefix}, 预期值:{expected}, 实际值:{actual}')