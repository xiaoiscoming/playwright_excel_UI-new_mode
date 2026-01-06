import time
from .logger_handler import logger
from dingtalkchatbot.chatbot import DingtalkChatbot


class SendDingMsg(object):
    def __init__(self, **kwargs):
        self.content = kwargs.get('text_str', '')
        self.webhook = kwargs.get('webhook', '')
        self.secret = kwargs.get('secret', '')

    def send_ding_msg(self):
        robot = DingtalkChatbot(self.webhook, secret=self.secret)

        flag, times = False, 3
        while times > 0:
            try:
                resp = robot.send_markdown(title='UI自动化', text=self.content, is_at_all=False)
            except Exception as e:
                logger.error(e)
                times -= 1
                time.sleep(5)
            else:
                if resp.get('errmsg', '') == 'ok':
                    flag = True
                    times = 0
                else:
                    times -= 1
        logger.error('发送钉钉推送失败') if not flag else logger.success('发送钉钉推送成功')
