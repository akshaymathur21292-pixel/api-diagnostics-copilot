import time
class CircuitBreaker:
    def __init__(self, threshold=3, cooldown=2):
        self.threshold=threshold; self.cooldown=cooldown; self.failures=0; self.opened=None
    def call(self, fn):
        if self.opened is not None and time.monotonic()-self.opened<self.cooldown: raise RuntimeError('Circuit OPEN')
        try: result=fn()
        except Exception:
            self.failures+=1
            if self.failures>=self.threshold: self.opened=time.monotonic()
            raise
        self.failures=0; self.opened=None; return result
if __name__=='__main__':
    breaker=CircuitBreaker()
    def fail(): raise ConnectionError('Downstream unavailable')
    for _ in range(4):
        try: breaker.call(fail)
        except Exception as e: print(e)
    time.sleep(2.1); print(breaker.call(lambda:'Recovered'))
