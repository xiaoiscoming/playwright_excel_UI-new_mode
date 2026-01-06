from common import parse_jsonpath
from .base_handler import BaseHandler, format_params


class DBHandler(BaseHandler):
    @format_params
    def db(self, **kwargs):
        res = kwargs['db_obj'].select_db(kwargs['元素定位'])

        for k, v in dict(i.split(':') for i in kwargs['操作值'].split('\n')).items():
            self.temp_data[k.strip()] = parse_jsonpath({'data': res}, v.strip())
