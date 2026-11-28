# WARNING: MOCK ONLY. F-01/F-02 NOT_IMPLEMENTED.
class InMemoryReplayStore:
    def __init__(self): self._seen = set()
    def claim_once(self, jti, ttl):
        if jti in self._seen: return False
        self._seen.add(jti); return True
