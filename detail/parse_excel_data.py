import os
from copy import deepcopy
from common import OpenpyxlHandler, logger


def parse_excel_data(name, path, filename: list = None, mark=None, **kwargs):
    excel_data = [] if name == 'testplan' else {}
    switch_key = False if name == 'testplan' else True
    filename_list = []
    filename_cp = deepcopy(filename)

    logger.info(f'{name}类型解析')
    for file in os.listdir(path):
        if file.endswith('.xlsx') and not file.startswith('.~') and (not filename or (filename and file.split('.xlsx')[0] in filename)):
            logger.info(f'开始解析{file}文件')
            parse_data: dict = OpenpyxlHandler(path, file, switch_key).collect_case()
            logger.info(f'解析数据:{parse_data}')
            
            if name == 'testplan':
                for _, items in parse_data.items():
                    for item in items:
                        if item['是否执行'].upper() != 'Y':
                            continue
                        if mark and item['优先级'] != mark:
                            continue
                        filename_list.append(item['用例名称'])
                        item['testplan'] = file
                        excel_data.append(item)
            elif name == 'page_object':
                for sheet, items in parse_data.items():
                    for item in items:
                        key = f'{sheet}.{item["关键字"]}'
                        if key in kwargs['key']:
                            excel_data[key] = item
                            kwargs['key'].remove(key)
            else:
                # temp_list = [item['元素定位'].split('${')[0] for _, items in parse_data.items() for item in items if item['元素定位'] and item['操作'] not in ['db', 'api']]
                # filename_list.extend(list(set(temp_list)))
                # excel_data.update(parse_data)

                temp_list = []
                for _, items in parse_data.items():
                    for item in items:
                        if item['元素定位'] and item['操作'] not in ['db', 'api']:
                            if ':${' in item['元素定位']:
                                item['元素定位'], item['更新数据'] = item['元素定位'].split(':$')
                            temp_list.append(item['元素定位'])
                filename_list.extend(set(temp_list))
                excel_data.update(parse_data)

            if filename_cp:
                filename_cp.remove(file.split('.xlsx')[0])
        else:
            continue
    else:
        if filename_cp:
            filename_str = ';'.join([f'{i}.xlsx' for i in filename_cp])
            raise Exception(f'{name}缺少excel文件:{filename_str}, 请检查!')
        if kwargs.get('key', []):
            raise Exception(f'{name}缺少定位元素:{kwargs["key"]}, 请检查!')

    return excel_data, list(set(filename_list))
