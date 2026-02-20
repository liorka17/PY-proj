class EventBus:
    def __init__(self):
        self._subs = {}

    def subscribe(self, event_name: str, callback):
        if event_name not in self._subs:
            self._subs[event_name] = []
        self._subs[event_name].append(callback)

    def emit(self, event_name: str, payload=None):
        if event_name not in self._subs:
            return
        for cb in list(self._subs[event_name]):
            try:
                cb(payload)
            except:
                pass