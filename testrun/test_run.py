import allure
import pytest
from common import logger
from detail import PageHandler


def test_run(request, testplan):
    allure.step(f'【{testplan["用例名称"]}】开始执行')

    for step in request.session.testcase[testplan['用例名称']]:
        with allure.step(f'{step["序号"]}: {step["测试步骤"]}'):
            logger.info(f'操作数据: {step}')

            if step['操作'] == 'login':
                # 关闭上个page
                if hasattr(request.session, 'page_handler'):
                    request.session.page_handler.page.close()
                request.session.page_handler = PageHandler(request.session.context[step['操作值']])
                # 兼容多个page情况下截图
                request.session.page_role = step['操作值']
                continue

            if step['操作'] in ['db', 'api']:
                operate = step['操作']
                if operate == 'db':
                    step['db_obj'] = request.session.db_obj
            else:
                if step['元素定位']:
                    step.update(request.session.po_data[step['元素定位']])
                    operate = step['定位方式']
                else:
                    operate = step['操作']

            allure.attach(f'操作:{operate}, 操作数据:{step}', '操作关键字', allure.attachment_type.TEXT)
            # 保存当前step参数
            request.session.operate_data = {**step, 'operate': operate}

            # 定位元素及操作
            if hasattr(request.session, 'page_handler'):
                getattr(request.session.page_handler, operate)(**step)
            else:
                pytest.fail('暂未初始化登录操作,请校验')

            # 所有步骤截图集成到报告
            # if request.session.config_data.get('screenshot', False) and step['操作'] not in ['db', 'api']:
            if step['操作'] not in ['db', 'api']:
                allure.attach(request.session.page_handler.page.screenshot(), '操作截图', attachment_type=allure.attachment_type.PNG)
