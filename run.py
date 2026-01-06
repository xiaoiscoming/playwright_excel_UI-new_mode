import os
import sys

import pytest


if __name__ == '__main__':
    # 设置编码为UTF-8
    if sys.platform == 'win32':
        # Windows系统设置编码
        os.system('chcp 65001')  # 切换到UTF-8代码页
        sys.stdout.reconfigure(encoding='utf-8')

    pytest.main(['-vs', '-m', 'P0', '--alluredir', './report/xml'])
    # 生成Allure报告
    # 方式1：使用命令行
    # 检查allure是否可用
    try:
        # 先尝试生成Allure报告
        os.system('allure generate ./report/xml -o ./report/html --clean')
        print("✅ Allure报告生成成功")
    except:
        # 如果失败，生成pytest-html报告
        print("⚠️  Allure不可用，生成pytest-html报告")
        pytest.main(['--html=./report/fallback_report.html',
                     '--self-contained-html', '-m', 'P0'])
        print(f"✅ 备用报告生成完成: ./report/fallback_report.html")