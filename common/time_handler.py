import pendulum


class TimeHandler(object):
    @staticmethod
    def get_datetime_now(now=None):
        return pendulum.parse(str(now)) if now else pendulum.now()

    @staticmethod
    def timedelta_datetime(now=None, format_str='%Y-%m-%d %H:%M:%S', **kwargs):
        day = kwargs.get('day', 0)
        hour = kwargs.get('hour', 0)
        minute = kwargs.get('minute', 0)

        update_time = TimeHandler.get_datetime_now(now).add(days=day, hours=hour, minutes=minute)
        if format_str:
            return update_time.strftime(format_str)
        return update_time

    @staticmethod
    def start_or_end_datetime(now=None, start_flag: bool = True, format_str='%Y-%m-%d %H:%M:%S'):
        update_time = TimeHandler.get_datetime_now(now)
        update_time = update_time.start_of('day') if start_flag else update_time.end_of('day')
        if format_str:
            return update_time.strftime(format_str)
        return update_time

    @staticmethod
    def get_timestamp(now=None):
        return now.int_timestamp if now else TimeHandler.get_datetime_now().int_timestamp

    @staticmethod
    def format_timestamp(timestamp, format_str='%Y-%m-%d %H:%M:%S', **kwargs):
        return pendulum.from_timestamp(timestamp).strftime(format_str)

    @staticmethod
    def cmp_datetime(now=None):
        try:
            return TimeHandler.get_datetime_now(now) <= TimeHandler.get_datetime_now()
        except Exception as e:
            return False
