from os import path


# 获取根目录路径
def get_base_dir():
    return path.dirname(path.dirname(__file__))

base_dir = get_base_dir()
