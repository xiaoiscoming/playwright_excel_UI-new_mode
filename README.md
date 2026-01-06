# playwright_excel_UI

### 介绍
基于pytest框架和playwright插件利用excel模板进行UI元素定位操作的通用框架


#### 环境安装
    项目基于python3.7.9版本开发测试，其他版本暂未测试。
    项目依赖参考requirements.txt。
    1) 安装python3.7.9
    2) 安装第三方依赖包
        pip install -r requirements.txt
    3）playwright浏览器依赖安装: 
        playwright install chromium


#### playwright录制
    python3 -m playwright codegen https://10.0.70.89/#/login --ignore-https-errors

#### allure生成报告
    后期集成到jenkins后利用allure插件可自动生成html报告，故代码不做处理。
    手动生成命令：
        allure generate ./xml/ -o ./html/  --clean
#### 适用规则
    1）input: input输入框、富文本
    2）click: 按钮
    3）select: 单选、复选、下拉列表
