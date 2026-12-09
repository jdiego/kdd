class LoteTask:
    def process(self):
        locked = self._locked_lines_sorted()
        if not locked:
            return  # early return silencioso

    def run(self):
        self.process()
        self.notify_success()
