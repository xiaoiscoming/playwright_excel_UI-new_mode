import os, shutil, allure, pytest
from os.path import join
from common import base_dir, TimeHandler, SendDingMsg, YamlHandler, db_handler_map
from detail import parse_excel_data, init_login_auth


def pytest_addoption(parser):
    parser.addoption("--headless", action="store", default="false", help="是否开启无头模式")
    # parser.addoption("--scrot", action="store", default="all", help="报告是否集成截图")
    parser.addoption("--brws", action="store", default="chromium", help="执行浏览器,支持chromium、firefox、webkit")
    parser.addoption("--excel_file", action="store", default="", help="执行某个testplan文件")


def pytest_sessionstart(session):
    # 校验执行单个testplan
    excel_file = session.config.option.excel_file
    if excel_file:
        if not [file for file in os.listdir(join(base_dir, 'testplan')) if file.endswith('.xlsx') and not file.startswith('.~') and file == excel_file]:
            raise Exception(f'testplan目录下暂不存在excel文件: {excel_file}, 请检查!')

    # 获取配置信息
    config_data: dict = YamlHandler().get_data()
    config_data['headless'] = False if session.config.option.headless.upper() == 'FALSE' else True
    # config_data['screenshot'] = False if session.config.option.scrot.upper() == 'WHEN_FAIL' else True
    config_data['browser'] = {'chromium': 'chromium', 'firefox': 'firefox', 'webkit': 'webkit'}.get(session.config.option.brws, 'chromium')
    session.db_obj = db_handler_map[config_data['db_type']](**config_data['db_config'])
    session.config_data = config_data

    # 初始化文件件
    folder_path = os.path.join(base_dir, 'auth')
    if os.path.exists(folder_path):
        shutil.rmtree(folder_path)
    os.makedirs(folder_path)

    # 账户登录并初始化playwright浏览器对象
    init_login_auth(config_data)

    # 获取测试计划
    testplan, filename = parse_excel_data('testplan', join(base_dir, 'testplan'), filename=[excel_file.split('.xlsx')[0]] if excel_file else [], mark=session.config.option.markexpr)
    # 获取测试计划引用的测试用例
    testcase, filename = parse_excel_data('testcase', join(base_dir, 'testcase'), filename=filename)
    # 获取测试用例引用的po
    po_data, _ = parse_excel_data('page_object', join(base_dir, 'page_object'), list(set([file.split('.')[0] for file in filename])), **{'key': filename})

    session.testplan = testplan
    session.testcase = testcase
    session.po_data = po_data
    session.summary_result = {}


def pytest_generate_tests(metafunc):
    if 'testplan' in metafunc.fixturenames:
        return metafunc.parametrize('testplan', metafunc.definition.session.testplan)


def pytest_collection_modifyitems(session, config, items):
    for item in items:
        # 根据testplan拆分显示测试用例
        item._nodeid = f"{item.callspec.params['testplan']['testplan']}::{item._nodeid.split('::')[1]}"
        item._pyfuncitem.name = item.callspec.params["testplan"]["用例名称"]
        item.config.option.markexpr = ''


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    if rep.when == 'call':
        if not rep.passed:
            item.session.summary_result.setdefault(rep.fspath, {}).setdefault('fail', 0)
            item.session.summary_result[rep.fspath]['fail'] += 1

            # 修改错误详情
            if hasattr(item.session, 'operate_data'):
                err = call.excinfo
                err.value.args = (f'执行参数: {item.session.operate_data}, 元素定位或执行失败',)

            page = item.funcargs['get_context'][item.session.page_role].pages[0]
            # allure.attach.file(page.video.path(), attachment_type=allure.attachment_type.WEBM, extension='webm')
            allure.attach(page.screenshot(), '失败截图', attachment_type=allure.attachment_type.PNG)
        # 根据testplan保存执行结果
        item.session.summary_result.setdefault(rep.fspath, {}).setdefault('total', 0)
        item.session.summary_result[rep.fspath]['total'] += 1
    elif rep.when == 'teardown' and hasattr(item.session, 'page_handler'):
        item.session.page_handler.temp_data = {}


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    config_data: dict = terminalreporter._session.config_data

    webhook = config_data.get('notice_info', {}).get('url')
    if not webhook:
        return True

    duration = TimeHandler.get_timestamp() - terminalreporter._sessionstarttime
    duration = '%.2f小时' % (duration / 3600) if duration >= 3600 else '%.2f分' % (duration / 60)

    text_str = f'### **【{config_data["project"]}】项目测试报告**<br />\n\n\n\n ---------- '
    text_str += f'\n\n运行环境: **{config_data["host"]}**\n\n执行时间: **{TimeHandler.format_timestamp(terminalreporter._sessionstarttime)}**\n\n运行耗时: **{duration}**'

    for testplan, result in terminalreporter._session.summary_result.items():
        text_str += f'\n\n\n\n ---------- \n\n测试计划: {testplan}\n\n'
        text_str += f'\n\n* 用例总数: {result["total"]}\n\n'
        text_str += f'\n\n* <font color="#dd0000">失败总数: {result.get("fail", 0)}</font>\n\n'

    # TODO 修改jenkins报告地址
    text_str += f'\n\n[查看详情报告]({config_data["host"]})'

    print("------------查看详情报告内容------------"+text_str)

    SendDingMsg(**{'webhook': webhook, 'secret': config_data['notice_info']['secret'], 'text_str': text_str}).send_ding_msg()
