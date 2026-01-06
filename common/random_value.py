from faker import Faker
from random import randint
from netaddr import IPNetwork


class RandomValue(object):
    faker = Faker(locale='zh_CN')

    @classmethod
    def port(cls, **kwargs):
        return randint(2, 65535)

    @classmethod
    def ipv4(cls, **kwargs):
        return cls.faker.ipv4(network=False)  # ipv4地址

    @classmethod
    def host(cls, **kwargs):
        return cls.faker.hostname()

    @classmethod
    def uuid4(cls, **kwargs):
        return cls.faker.uuid4().replace('-', '')

    @classmethod
    def ipv6(cls, **kwargs):
        return cls.faker.ipv6()

    @classmethod
    def phone_number(cls, **kwargs):
        return cls.faker.phone_number()

    @classmethod
    def ip_network(cls, **kwargs):
        return IPNetwork(cls.ipv4())

    @classmethod
    def year(cls, **kwargs):
        return cls.faker.year()

    @classmethod
    def month(cls, **kwargs):
        return cls.faker.month()

    @classmethod
    def random_number(cls, **kwargs):
        return str(cls.faker.random_number(digits=kwargs.get('digits', 4)))

    @classmethod
    def random_float(cls, **kwargs):
        min_value = kwargs.get('min_value', 1)
        max_value = kwargs.get('max_value', 9)
        digits=kwargs.get('digits', 1)
        return round(cls.faker.pyfloat(min_value=min_value, max_value=max_value), digits)

    @classmethod
    def mac_address(cls, **kwargs):
        return str(cls.faker.mac_address())
