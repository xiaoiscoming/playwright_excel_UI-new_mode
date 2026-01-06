import psycopg2.extras
from common import logger


class GaussHandler(object):
    def __init__(self, **kwargs):
        self.conn = psycopg2.connect(**kwargs)
        self.conn.set_client_encoding('utf-8')
        self.cur = self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    def select_db(self, sql: str):
        try:
            self.cur.execute(sql)
            rows = self.cur.fetchall()
        except Exception as e:
            logger.info(f"sql: {sql}执行失败, 原因: {e}")
            return []
        else:
            return [dict(i) for i in rows]

    def execute_db(self, sql: str):
        try:
            self.cur.execute(sql)
            self.conn.commit()
        except Exception as e:
            logger.error(f'sql: {sql}执行失败, 原因: {e}')
            self.conn.rollback()

    def close_db(self):
        self.cur.close()
        self.conn.close()
