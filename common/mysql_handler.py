import pymysql
from common import logger


class MysqlHandler(object):
    def __init__(self, **kwargs):
        self.conn = pymysql.connect(
            **kwargs,
            autocommit=True,
            charset="utf8"
        )
        self.cur = self.conn.cursor(cursor=pymysql.cursors.DictCursor)

    def select_db(self, sql: str):
        try:
            self.cur.execute(sql)
            return self.cur.fetchall()
        except Exception as e:
            logger.info(f"sql: {sql}执行失败, 原因: {e}")
            return []

    def execute_db(self, sql: str):
        try:
            self.conn.ping(reconnect=True)
            self.cur.execute(sql)
            self.conn.commit()
        except Exception as e:
            logger.info(f"sql: {sql}执行失败, 原因: {e}")
            self.conn.rollback()

    def close_conn(self):
        self.cur.close()
        self.conn.close()
