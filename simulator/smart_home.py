from .devices import Device

class SmartHome:
    def __init__(self,name='Home'):
        self.name=name; self.devices={}; self.log=[]; self.rules=[]; self.listeners=[]
    def add_device(self,name,kind):
        if name in self.devices:
            if self.devices[name].kind==kind: return self.devices[name]
            raise ValueError(f'Device {name} already exists as {self.devices[name].kind}, not {kind}')
        self.devices[name]=Device(name,kind); return self.devices[name]
    def subscribe(self,callback):
        if callback not in self.listeners: self.listeners.append(callback)
    def unsubscribe(self,callback):
        if callback in self.listeners: self.listeners.remove(callback)
    def notify(self):
        for callback in list(self.listeners): callback(self)
    def apply(self,action,name,value=None):
        d=self.devices[name]
        if action=='TURN': d.on=(value=='ON')
        elif action=='LOCK': d.locked=True
        elif action=='UNLOCK': d.locked=False
        elif action=='SET_SPEED': d.speed=int(value)
        elif action=='SET_BRIGHTNESS': d.brightness=int(value)
        self.log.append(f'{action} {name} {value if value is not None else ""}'.strip())
        self.notify()
    def set_sensor(self,name,**values):
        d=self.devices[name]
        if d.kind!='SENSOR': raise ValueError(f'{name} is not a sensor')
        for key,val in values.items():
            if key not in ('temperature','motion'): raise ValueError(f'Unknown sensor field {key}')
            setattr(d,key,val)
        self.log.append(f'SENSOR {name} {values}')
        for callback in list(self.rules): callback()
        self.notify()
