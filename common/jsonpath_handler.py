from jsonpath import jsonpath
from jsonpath_ng import parse

def parse_jsonpath(data: dict, command: str, origin_value: bool = False, parse_type: str = 'jsonpath'):
    try:
        if parse_type == 'jsonpath':
            value = jsonpath(data, command)
            if isinstance(value, list):
                if not origin_value:
                    value = value if len(value) > 1 else value[0]
            else:
                value = ''
        else:
            value = [i.value for i in parse(command).find(data)]
            value = value if len(value) > 1 else value[0]
    except Exception as e:
        return ''
    else:
        return value
