class Scheduler:
    """Deterministic minute-of-day scheduler, suitable for tests and simulation."""
    def __init__(self): self.jobs=[]
    def add(self,hour,minute,callback): self.jobs.append((hour*60+minute,callback))
    def run_at(self,hour,minute):
        for at,cb in list(self.jobs):
            if at==hour*60+minute: cb()
