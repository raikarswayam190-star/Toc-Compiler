"""Live CustomTkinter dashboard bound directly to a SmartHome simulator."""
import customtkinter as ctk

class DashboardFrame(ctk.CTkFrame):
    """Interactive six-device dashboard plus live program-defined devices."""
    PRESETS=(
        ('Living room light','living_room_light','LIGHT'),
        ('Bedroom light','bedroom_light','LIGHT'),
        ('Bedroom fan','bedroom_fan','FAN'),
        ('Main door','main_door','DOOR'),
        ('Temperature sensor','temperature_sensor','SENSOR'),
        ('Motion sensor','motion_sensor','SENSOR'),
    )
    def __init__(self,master,home,**kwargs):
        super().__init__(master,fg_color='transparent',**kwargs); self.home=home; self.cards={}; self._signature=None
        self.grid_columnconfigure(0,weight=1); self.grid_rowconfigure(1,weight=1)
        top=ctk.CTkFrame(self,fg_color='transparent'); top.grid(row=0,column=0,sticky='ew',pady=(0,10))
        ctk.CTkLabel(top,text='Smart home',font=('Segoe UI',24,'bold')).pack(side='left')
        self.live=ctk.CTkLabel(top,text='SIMULATOR LIVE',text_color='#50d6b0',font=('Segoe UI',11,'bold')); self.live.pack(side='right')
        self.scroller=ctk.CTkScrollableFrame(self,fg_color='transparent'); self.scroller.grid(row=1,column=0,sticky='nsew')
        for col in range(3): self.scroller.grid_columnconfigure(col,weight=1)
        self.history=ctk.CTkTextbox(self,height=105,font=('Cascadia Code',11)); self.history.grid(row=2,column=0,sticky='ew',pady=(10,0))
        self.home.subscribe(self._on_change); self.refresh()
    def set_home(self,home):
        if self.home is not home:
            self.home.unsubscribe(self._on_change); self.home=home; self.home.subscribe(self._on_change); self._signature=None
        self.refresh()
    def _on_change(self,_home): self.after(0,self.refresh)
    def refresh(self):
        signature=tuple((name,d.kind) for name,d in self.home.devices.items())
        if signature!=self._signature:
            for child in self.scroller.winfo_children(): child.destroy()
            self.cards={}; ordered=[]
            for title,key,kind in self.PRESETS:
                if key not in self.home.devices: self.home.add_device(key,kind)
                ordered.append((title,key))
            preset_names={key for _,key,_ in self.PRESETS}
            ordered.extend((name.replace('_',' ').title(),name) for name,d in self.home.devices.items() if name not in preset_names)
            for index,(title,key) in enumerate(ordered):
                card=self._make_card(title,key); card.grid(row=index//3,column=index%3,padx=6,pady=6,sticky='nsew'); self.cards[key]=card
            self._signature=tuple((name,d.kind) for name,d in self.home.devices.items())
        for name,card in self.cards.items():
            d=self.home.devices.get(name)
            if d: card.update_state(d)
        rows=self.home.log[-30:]
        self.history.configure(state='normal'); self.history.delete('1.0','end'); self.history.insert('end','EXECUTION HISTORY\n'+'\n'.join(rows)); self.history.configure(state='disabled')
    def _make_card(self,title,name):
        d=self.home.devices[name]; card=DeviceCard(self.scroller,title,name,d,self.home); return card

class DeviceCard(ctk.CTkFrame):
    def __init__(self,master,title,name,device,home):
        super().__init__(master,corner_radius=14,fg_color=('#f5f7fa','#151e2b'),border_width=1,border_color='#293648'); self.device_name=name; self.home=home
        self.grid_columnconfigure(0,weight=1)
        self.title=ctk.CTkLabel(self,text=title,font=('Segoe UI',16,'bold'),anchor='w'); self.title.grid(row=0,column=0,padx=14,pady=(12,2),sticky='ew')
        self.status=ctk.CTkLabel(self,text='',font=('Segoe UI',12),anchor='w'); self.status.grid(row=1,column=0,padx=14,pady=(0,6),sticky='ew')
        kind=device.kind
        if kind=='LIGHT':
            actions=ctk.CTkFrame(self,fg_color='transparent'); actions.grid(row=2,column=0,padx=10,sticky='ew')
            ctk.CTkButton(actions,text='ON',width=66,fg_color='#45d7b0',text_color='#08120f',hover_color='#32bd9a',command=lambda:self.home.apply('TURN',name,'ON')).pack(side='left',padx=3)
            ctk.CTkButton(actions,text='OFF',width=66,fg_color='#293648',hover_color='#36475d',command=lambda:self.home.apply('TURN',name,'OFF')).pack(side='left',padx=3)
            self.control=ctk.CTkSlider(self,from_=0,to=100,number_of_steps=100,command=lambda v:self.home.apply('SET_BRIGHTNESS',name,int(v))); self.control.grid(row=3,column=0,padx=14,pady=(8,14),sticky='ew')
        elif kind=='FAN':
            ctk.CTkButton(self,text='Toggle power',command=lambda:self.home.apply('TURN',name,'OFF' if self.home.devices[name].on else 'ON')).grid(row=2,column=0,padx=14,pady=3,sticky='ew')
            self.control=ctk.CTkSlider(self,from_=1,to=5,number_of_steps=4,command=lambda v:self.home.apply('SET_SPEED',name,round(v))); self.control.grid(row=3,column=0,padx=14,pady=(8,14),sticky='ew')
        elif kind=='DOOR':
            self.control=ctk.CTkButton(self,text='Lock / unlock',command=lambda:self.home.apply('UNLOCK' if self.home.devices[name].locked else 'LOCK',name)); self.control.grid(row=2,column=0,padx=14,pady=(5,14),sticky='ew')
        else:
            if name=='temperature_sensor' or 'temperature' in name:
                self.control=ctk.CTkSlider(self,from_=-5,to=45,number_of_steps=100,command=lambda v:self.home.set_sensor(name,temperature=round(v,1))); self.control.grid(row=2,column=0,padx=14,pady=(5,14),sticky='ew')
            else:
                self.control=ctk.CTkSwitch(self,text='Motion detected',command=lambda:self.home.set_sensor(name,motion=bool(self.control.get()))); self.control.grid(row=2,column=0,padx=14,pady=(5,14),sticky='w')
    def update_state(self,d):
        active=False
        if d.kind=='LIGHT': active=d.on; text=f"{'● ON' if d.on else '○ OFF'}  ·  Brightness {d.brightness}%"; self.control.set(d.brightness)
        elif d.kind=='FAN': active=d.on; text=f"{'● ON' if d.on else '○ OFF'}  ·  Speed {d.speed}/5"; self.control.set(d.speed)
        elif d.kind=='DOOR': active=d.locked; text='● LOCKED' if d.locked else '○ UNLOCKED'
        elif self.device_name=='temperature_sensor' or 'temperature' in self.device_name:
            active=True; text=f'● {d.temperature:.1f} °C'; self.control.set(d.temperature)
        else:
            active=d.motion; text='● MOTION DETECTED' if d.motion else '○ NO MOTION'; self.control.select() if d.motion else self.control.deselect()
        self.status.configure(text=text,text_color='#45d7b0' if active else '#91a0b4')
        self.configure(border_color='#347e6d' if active else '#293648')

def device_summary(home): return {name:device.as_dict() for name,device in home.devices.items()}
