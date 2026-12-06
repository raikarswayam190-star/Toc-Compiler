from simulator.scheduler import Scheduler

def test_deterministic_time():
    seen=[]; s=Scheduler(); s.add(22,0,lambda:seen.append('night')); s.run_at(21,59); s.run_at(22,0)
    assert seen==['night']
