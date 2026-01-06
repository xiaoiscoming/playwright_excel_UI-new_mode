import yaml
from os import path
from .get_basedir import base_dir


class YamlHandler(object):
    def __init__(self, file='setting.yaml'):
        self.file = path.join(base_dir, 'config', file)

    def get_data(self, key=None):
        with open(self.file, 'r', encoding='utf-8') as f:
            res = yaml.safe_load(f)
        return res.get(key, '') if key else res

    def save_data(self, data: dict):
        with open(self.file, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, allow_unicode=True)
