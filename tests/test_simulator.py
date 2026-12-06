from compiler.compiler_engine import CompilerEngine

def test_run_updates_state_and_sensor_rule():
    src='HOME X { DEVICE s : SENSOR; DEVICE f : FAN; WHEN s.temperature > 25 { TURN f ON; } }'
    result,home=CompilerEngine().compile_and_run(src)
    home.set_sensor('s',temperature=30)
    assert home.devices['f'].on

def test_example_execution():
    src='HOME X { DEVICE l : LIGHT; TURN l ON; }'
    _,home=CompilerEngine().compile_and_run(src)
    assert home.devices['l'].on

def test_schedule_waits_for_matching_time():
    src='HOME X { DEVICE d : DOOR; AT 22:00 { LOCK d; } }'
    _,home=CompilerEngine().compile_and_run(src)
    assert not home.devices['d'].locked
    _,home=CompilerEngine().compile_and_run(src,at_time=(22,0))
    assert home.devices['d'].locked

def test_dashboard_controls_mutate_shared_simulator_state():
    from simulator.smart_home import SmartHome
    home=SmartHome()
    home.add_device('living_room_light','LIGHT')
    home.add_device('bedroom_fan','FAN')
    home.add_device('main_door','DOOR')
    home.add_device('temperature_sensor','SENSOR')
    home.add_device('motion_sensor','SENSOR')
    home.apply('TURN','living_room_light','ON')
    home.apply('SET_BRIGHTNESS','living_room_light',45)
    home.apply('TURN','bedroom_fan','ON')
    home.apply('SET_SPEED','bedroom_fan',4)
    home.apply('LOCK','main_door')
    home.set_sensor('temperature_sensor',temperature=29.5)
    home.set_sensor('motion_sensor',motion=True)
    assert home.devices['living_room_light'].on and home.devices['living_room_light'].brightness==45
    assert home.devices['bedroom_fan'].on and home.devices['bedroom_fan'].speed==4
    assert home.devices['main_door'].locked
    assert home.devices['temperature_sensor'].temperature==29.5 and home.devices['motion_sensor'].motion
    assert len(home.log)==7
