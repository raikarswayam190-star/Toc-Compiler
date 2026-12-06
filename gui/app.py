import customtkinter as ctk
from tkinter import filedialog
from compiler.compiler_engine import CompilerEngine
from simulator.smart_home import SmartHome
from gui.dashboard import DashboardFrame
from gui.compiler_panel import CompilerPanel
from gui.theme import BG, SIDEBAR, PANEL, PANEL_RAISED, ACCENT, TEXT, MUTED, OUTLINE

DEMO_SOURCE = '''HOME DemoHome {
  DEVICE living_room_light : LIGHT;
  DEVICE temperature_sensor : SENSOR;
  DEVICE bedroom_fan : FAN;
  WHEN temperature_sensor.temperature > 26 {
    TURN living_room_light ON;
    SET bedroom_fan SPEED 3;
    TURN bedroom_fan ON;
  }
  AT 22:00 { TURN living_room_light OFF; }
}
'''
DEMO_SYNTAX_ERROR = 'HOME Broken { DEVICE lamp LIGHT; }'
DEMO_SEMANTIC_ERROR = 'HOME Broken { DEVICE entry_lock : DOOR; TURN entry_lock ON; }'

class App(ctk.CTk):
    def __init__(self):
        super().__init__(); self.title('SmartHomeScript Studio'); self.geometry('1360x860'); self.minsize(860,620)
        ctk.set_appearance_mode('dark'); ctk.set_default_color_theme('green'); self.configure(fg_color=BG); self.engine=CompilerEngine(); self.path=None
        self.home=SmartHome('My Smart Home')
        for name,kind in (('living_room_light','LIGHT'),('bedroom_light','LIGHT'),('bedroom_fan','FAN'),('main_door','DOOR'),('temperature_sensor','SENSOR'),('motion_sensor','SENSOR')): self.home.add_device(name,kind)
        self.grid_columnconfigure(1,weight=1); self.grid_rowconfigure(0,weight=1)
        side=ctk.CTkFrame(self,width=220,corner_radius=0,fg_color=SIDEBAR); side.grid(row=0,column=0,sticky='nsew'); side.grid_propagate(False); side.grid_rowconfigure(10,weight=1)
        ctk.CTkLabel(side,text='SMART HOME',font=('Segoe UI',10,'bold'),text_color=ACCENT).grid(row=0,column=0,padx=20,pady=(22,2),sticky='w')
        ctk.CTkLabel(side,text='Script Studio',font=('Segoe UI',22,'bold'),text_color=TEXT).grid(row=1,column=0,padx=20,pady=(0,24),sticky='w')
        ctk.CTkLabel(side,text='WORKSPACE',font=('Segoe UI',9,'bold'),text_color=MUTED).grid(row=2,column=0,padx=20,pady=(0,6),sticky='w')
        self.nav_buttons={}
        for i,name in enumerate(('Home','Code Editor','Compiler','Simulator','Demonstration'),3):
            action={'Home':self.show_dashboard,'Code Editor':self.show_editor,'Compiler':self.show_compiler,'Simulator':self.show_dashboard,'Demonstration':self.show_demo}[name]
            button=ctk.CTkButton(side,text=name,anchor='w',height=40,corner_radius=9,fg_color='transparent',text_color=MUTED,hover_color=PANEL_RAISED,command=action)
            button.grid(row=i,column=0,padx=10,pady=3,sticky='ew'); self.nav_buttons[name]=button
        ctk.CTkFrame(side,height=1,fg_color=OUTLINE).grid(row=8,column=0,padx=16,pady=18,sticky='ew')
        ctk.CTkLabel(side,text='LOCAL SIMULATOR',font=('Segoe UI',9,'bold'),text_color=MUTED).grid(row=9,column=0,padx=20,pady=4,sticky='sw')
        ctk.CTkLabel(side,text='●  All devices simulated',font=('Segoe UI',11),text_color=ACCENT).grid(row=10,column=0,padx=20,pady=16,sticky='sw')
        main=ctk.CTkFrame(self,fg_color='transparent'); main.grid(row=0,column=1,padx=22,pady=18,sticky='nsew'); main.grid_columnconfigure(0,weight=1); main.grid_rowconfigure(1,weight=1)
        header=ctk.CTkFrame(main,fg_color='transparent'); header.grid(row=0,column=0,sticky='ew',pady=(0,12))
        ctk.CTkLabel(header,text='Automation workspace',font=('Segoe UI',24,'bold'),text_color=TEXT).pack(side='left')
        for label,fn in [('Open',self.open_file),('Save',self.save_file),('Compile',self.compile),('Run',self.run),('Reset',self.reset)]: ctk.CTkButton(header,text=label,command=fn,width=78).pack(side='right',padx=4)
        self.views=ctk.CTkTabview(main,fg_color=PANEL,segmented_button_selected_color=ACCENT,segmented_button_selected_hover_color=ACCENT,border_width=1,border_color=OUTLINE)
        self.views.grid(row=1,column=0,sticky='nsew')
        for tab in ('Editor','Compiler','Simulator','Demo'): self.views.add(tab)
        editor_tab=self.views.tab('Editor'); editor_tab.grid_columnconfigure(0,weight=1); editor_tab.grid_rowconfigure(0,weight=1)
        split=ctk.CTkFrame(editor_tab,fg_color=PANEL,corner_radius=12); split.grid(row=0,column=0,padx=8,pady=8,sticky='nsew'); split.grid_columnconfigure((0,1),weight=1); split.grid_rowconfigure(1,weight=1); self.split=split
        ctk.CTkLabel(split,text='SOURCE  ·  .shs',anchor='w').grid(row=0,column=0,padx=14,pady=8,sticky='ew')
        ctk.CTkLabel(split,text='COMPILER OUTPUT',anchor='w').grid(row=0,column=1,padx=14,pady=8,sticky='ew')
        self.editor=ctk.CTkTextbox(split,font=('Cascadia Code',13),wrap='none'); self.editor.grid(row=1,column=0,padx=(10,5),pady=(0,10),sticky='nsew')
        self.output=ctk.CTkTextbox(split,font=('Cascadia Code',12),wrap='none'); self.output.grid(row=1,column=1,padx=(5,10),pady=(0,10),sticky='nsew')
        self.status=ctk.CTkLabel(main,text='Ready · compile a program to inspect tokens, AST, IR, and instructions',anchor='w'); self.status.grid(row=2,column=0,pady=8,sticky='ew')
        simulator_tab=self.views.tab('Simulator'); simulator_tab.grid_columnconfigure(0,weight=1); simulator_tab.grid_rowconfigure(0,weight=1)
        self.dashboard=DashboardFrame(simulator_tab,self.home); self.dashboard.grid(row=0,column=0,padx=8,pady=8,sticky='nsew')
        compiler_tab=self.views.tab('Compiler'); compiler_tab.grid_columnconfigure(0,weight=1); compiler_tab.grid_rowconfigure(0,weight=1)
        self.compiler_panel=CompilerPanel(compiler_tab); self.compiler_panel.grid(row=0,column=0,padx=10,pady=8,sticky='nsew')
        self._build_demo(self.views.tab('Demo'))
        self.editor.insert('1.0',DEMO_SOURCE)
        self.select_nav('Code Editor')
    def compile(self):
        try:
            self.result=self.engine.compile(self.editor.get('1.0','end')); r=self.result; self.compiler_panel.show_result(r); self.last_error=None
            self.output.delete('1.0','end'); self.output.insert('end','TOKENS\n'+ '\n'.join(map(str,r.tokens))+'\n\nAST\n'+r.ast_text+'\n\nSYMBOLS\n'+str(r.symbols)+'\n\nIR\n'+repr(r.intermediate)+'\n\nOPTIMIZED\n'+repr(r.optimized)+'\n\nINSTRUCTIONS\n'+repr(r.instructions))
            self.status.configure(text='Compilation successful',text_color='#50d6b0')
            return r
        except Exception as e: self.last_error=e; self.compiler_panel.show_failure(e); self.output.delete('1.0','end'); self.output.insert('end',str(e)); self.status.configure(text='Compilation failed',text_color='#ff7185')
        return None
    def run(self):
        try:
            result,home=self.engine.compile_and_run(self.editor.get('1.0','end'),home=self.home); self.home=home; self.dashboard.set_home(home); self.output.delete('1.0','end'); self.output.insert('end','SIMULATOR STATE\n'+repr({k:v.as_dict() for k,v in home.devices.items()})+'\n\nEXECUTION LOG\n'+'\n'.join(home.log)); self.status.configure(text='Simulation complete · dashboard state refreshed')
        except Exception as e: self.output.delete('1.0','end'); self.output.insert('end',str(e)); self.status.configure(text='Run failed',text_color='#ff7185')
    def show_dashboard(self):
        self.views.set('Simulator'); self.dashboard.set_home(self.home); self.select_nav('Simulator'); self.status.configure(text='Live dashboard · controls update the simulator and trigger sensor automations')
    def show_editor(self):
        self.views.set('Editor'); self.select_nav('Code Editor'); self.status.configure(text='Editor and compiler workspace')
    def show_compiler(self):
        self.views.set('Compiler'); self.select_nav('Compiler'); self.status.configure(text='Compiler phases and generated representations')
    def show_demo(self):
        self.views.set('Demo'); self.select_nav('Demonstration'); self.status.configure(text='Guided compiler demonstration')
    def select_nav(self,name):
        for label,button in self.nav_buttons.items():
            active=label==name
            button.configure(fg_color=PANEL_RAISED if active else 'transparent',text_color=ACCENT if active else MUTED)
    def _build_demo(self,parent):
        parent.grid_columnconfigure(0,weight=1); parent.grid_rowconfigure(2,weight=1)
        intro=ctk.CTkFrame(parent,fg_color='transparent'); intro.grid(row=0,column=0,sticky='ew',padx=12,pady=(12,4))
        ctk.CTkLabel(intro,text='Guided demonstration',font=('Segoe UI',23,'bold'),text_color=TEXT,anchor='w').pack(anchor='w')
        ctk.CTkLabel(intro,text='Compile a real sample, inspect each compiler phase, then run it in the live simulator.',font=('Segoe UI',12),text_color=MUTED,anchor='w').pack(anchor='w',pady=(2,0))
        actions=ctk.CTkFrame(parent,fg_color='transparent'); actions.grid(row=1,column=0,sticky='ew',padx=8,pady=8)
        buttons=(('Compile sample',self.demo_compile,ACCENT),('Execute sample',self.demo_run,'#276e61'),('Show syntax error',lambda:self.demo_error(DEMO_SYNTAX_ERROR),PANEL_RAISED),('Show semantic error',lambda:self.demo_error(DEMO_SEMANTIC_ERROR),PANEL_RAISED))
        for title,fn,color in buttons: ctk.CTkButton(actions,text=title,command=fn,fg_color=color,text_color='#08120f' if color==ACCENT else TEXT,corner_radius=9,height=36).pack(side='left',padx=4)
        self.demo_output=ctk.CTkTextbox(parent,font=('Cascadia Code',12),fg_color=PANEL,border_width=1,border_color=OUTLINE,wrap='word'); self.demo_output.grid(row=2,column=0,padx=12,pady=(4,12),sticky='nsew')
        self._demo_write('Choose Compile sample to see the source pass through the compiler, one phase at a time.')
    def _demo_write(self,text):
        self.demo_output.configure(state='normal'); self.demo_output.delete('1.0','end'); self.demo_output.insert('1.0',text); self.demo_output.configure(state='disabled')
    def _load_demo_source(self,source):
        self.editor.delete('1.0','end'); self.editor.insert('1.0',source)
    def demo_compile(self):
        self._load_demo_source(DEMO_SOURCE); result=self.compile()
        if result:
            steps=(('01  SOURCE',DEMO_SOURCE),('02  LEXER · tokens','\n'.join(map(str,result.tokens))),('03  PARSER · AST',result.ast_text),('04  SEMANTIC ANALYSIS · symbols',repr(result.symbols)),('05  INTERMEDIATE CODE · before optimization',repr(result.intermediate)),('06  OPTIMIZATION · after optimization',repr(result.optimized)),('07  CODE GENERATION · safe instructions',repr(result.instructions)))
            self._demo_write('\n\n'.join(f'{heading}\n{body}' for heading,body in steps)); self.views.set('Demo'); self.select_nav('Demonstration')
        else: self.views.set('Compiler'); self.select_nav('Compiler')
    def demo_run(self):
        self._load_demo_source(DEMO_SOURCE); result=self.compile()
        if not result: return
        self.run(); self.views.set('Demo'); self.select_nav('Demonstration')
        state={name:device.as_dict() for name,device in self.home.devices.items()}
        self._demo_write('DEMO EXECUTION COMPLETE\n\nDEVICE STATE\n'+repr(state)+'\n\nEXECUTION HISTORY\n'+'\n'.join(self.home.log[-20:]))
    def demo_error(self,source):
        self._load_demo_source(source); self.compile(); self.views.set('Demo'); self.select_nav('Demonstration')
        self._demo_write('ERROR EXAMPLE SOURCE\n'+source+'\n\nCOMPILER DIAGNOSTIC\n'+str(getattr(self,'last_error','No error reported'))+'\n\nOpen Compiler to see the failed pipeline stage.')
    def open_file(self):
        p=filedialog.askopenfilename(filetypes=[('SmartHomeScript','*.shs'),('All files','*.*')])
        if p: self.path=p; self.editor.delete('1.0','end'); self.editor.insert('1.0',open(p,encoding='utf-8').read())
    def save_file(self):
        p=self.path or filedialog.asksaveasfilename(defaultextension='.shs',filetypes=[('SmartHomeScript','*.shs')])
        if p: self.path=p; open(p,'w',encoding='utf-8').write(self.editor.get('1.0','end-1c'))
    def reset(self): self.editor.delete('1.0','end'); self.output.delete('1.0','end'); self.status.configure(text='Workspace reset')
