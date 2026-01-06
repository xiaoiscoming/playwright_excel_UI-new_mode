import urllib3
from json import loads
from common import logger
from .base_handler import BaseHandler, format_params

urllib3.disable_warnings()


class RequestHandler(BaseHandler):
    @format_params
    def api(self, **kwargs):
        # 解析api请求参数
        data = {k.strip(): v.strip() for k, v in dict(i.split(':', 1) for i in kwargs['元素定位'].split('\n')).items()}

        if hasattr(self, data['method']):
            resp = getattr(self, data['method'])(**data)
            logger.info(resp)
        else:
            logger.error(f'暂不支持{data["method"]}请求')

    def post(self, **kwargs):
        try:
            resp = self.page.request.post(url=kwargs['url'], data=loads(kwargs['params']))
            return {} if resp.status != 200 else resp.json()
        except Exception as e:
            logger.error(f'api请求失败,{e}')
            return {}

    def get(self, **kwargs):
        try:
            resp = self.page.request.get(url=kwargs['url'], params=loads(kwargs['params']))
            return {} if resp.status != 200 else resp.json()
        except Exception as e:
            logger.error(f'api请求失败,{e}')
            return {}

    def put(self, **kwargs):
        try:
            resp = self.page.request.put(url=kwargs['url'], data=loads(kwargs['params']))
            return {} if resp.status != 200 else resp.json()
        except Exception as e:
            logger.error(f'api请求失败,{e}')
            return {}

    def delete(self, **kwargs):
        try:
            resp = self.page.request.delete(url=kwargs['url'], data=loads(kwargs['params']))
            return {} if resp.status != 200 else resp.json()
        except Exception as e:
            logger.error(f'api请求失败,{e}')
            return {}
