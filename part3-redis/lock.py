"""распределенная блокировка на SET NX PX
"""
import time
import uuid

RELEASE_LUA = """
if redis.call('get', KEYS[1]) == ARGV[1] then
    return redis.call('del', KEYS[1])
end
return 0
"""


class RedisLock:
    """блокировка одного ключа: acquire с повторными попытками"""
    def __init__(self, client, name, ttl_ms=2000, wait_timeout_s=5.0, retry_delay_s=0.01):
        self.client = client 
        self.key = "lock:%s" % name
        self.ttl_ms = ttl_ms
        self.wait_timeout_s = wait_timeout_s
        self.retry_delay_s = retry_delay_s
        self.token = None
        self._release = client.register_script(RELEASE_LUA)

    def acquire(self):
        """
        попытка захватить лок до wait_timeout_s
        True при успехе
        """
        token = uuid.uuid4().hex
        deadline = time.monotonic() + self.wait_timeout_s
        while True:
            if self.client.set(self.key, token, nx=True, px=self.ttl_ms):
                self.token = token
                return True
            if time.monotonic() >= deadline:
                return False
            time.sleep(self.retry_delay_s)

    def release(self):
        """
        освобождение блокировки
        1 - освободили;
        0 - нет (блок не наш)
        """
        if self.token is None:
            return 0
        result = int(self._release(keys=[self.key], args=[self.token]))
        self.token = None
        return result