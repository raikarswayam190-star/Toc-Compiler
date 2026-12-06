"""Compiler pipeline visualization and phase result viewers."""
import customtkinter as ctk
from gui.theme import PANEL, PANEL_RAISED, ACCENT, TEXT, MUTED, ERROR, WARNING, OUTLINE

PHASES = (
    ('source', 'SOURCE'), ('lexer', 'LEXER'), ('parser', 'PARSER'), ('ast', 'AST'),
    ('semantic', 'SEMANTIC\nANALYSIS'), ('ir', 'INTERMEDIATE\nCODE'),
    ('optimizer', 'OPTIMIZATION'), ('codegen', 'CODE\nGENERATION'),
)

def phase_states(failed_phase=None):
    """Return display states in pipeline order, stopping after a failure."""
    states={}; failed_at=None
    if failed_phase is None: return {key:'pending' for key,_ in PHASES}
    aliases={'parser':'parser','lexer':'lexer','semantic':'semantic','optimizer':'optimizer','codegen':'codegen'}
    failed_at=aliases.get(failed_phase)
    reached_failure=False
    for key,_ in PHASES:
        if failed_at==key:
            states[key]='failed'; reached_failure=True
        elif reached_failure:
            states[key]='pending'
        else:
            states[key]='success'
    return states

class CompilerPanel(ctk.CTkFrame):
    def __init__(self,master,**kwargs):
        super().__init__(master,fg_color='transparent',**kwargs)
        self.grid_columnconfigure(0,weight=1); self.grid_rowconfigure(2,weight=1)
        ctk.CTkLabel(self,text='Compilation pipeline',font=('Segoe UI',22,'bold'),anchor='w').grid(row=0,column=0,sticky='ew',pady=(2,8))
        self.pipeline=ctk.CTkFrame(self,fg_color='transparent'); self.pipeline.grid(row=1,column=0,sticky='ew',pady=(0,12))
        self.phase_cards={}
        for i,(key,label) in enumerate(PHASES):
            row=i//4; col=(i%4)*2
            card=ctk.CTkFrame(self.pipeline,width=112,height=70,fg_color=PANEL,corner_radius=10,border_width=1,border_color=OUTLINE); card.grid(row=row,column=col,sticky='ew',padx=2,pady=2); card.grid_propagate(False)
            card.grid_columnconfigure(0,weight=1)
            title=ctk.CTkLabel(card,text=label,font=('Segoe UI',10,'bold'),text_color=TEXT); title.grid(row=0,column=0,padx=3,pady=(8,0))
            status=ctk.CTkLabel(card,text='● WAITING',font=('Segoe UI',9,'bold'),text_color=MUTED); status.grid(row=1,column=0,padx=3,pady=(2,5))
            self.phase_cards[key]=(card,status)
            if i%4<3: ctk.CTkLabel(self.pipeline,text='›',text_color=MUTED,font=('Segoe UI',17)).grid(row=row,column=col+1,padx=0)
        ctk.CTkLabel(self.pipeline,text='↙',text_color=MUTED,font=('Segoe UI',14)).grid(row=1,column=7,sticky='e')
        for i in range(8): self.pipeline.grid_columnconfigure(i,weight=1 if i%2==0 else 0)
        self.summary=ctk.CTkLabel(self,text='Compile a program to populate phase results.',anchor='w',text_color=MUTED); self.summary.grid(row=2,column=0,sticky='new',pady=(0,8))
        self.tabs=ctk.CTkTabview(self,fg_color=PANEL,segmented_button_selected_color=ACCENT,segmented_button_selected_hover_color=ACCENT,border_width=1,border_color=OUTLINE)
        self.tabs.grid(row=3,column=0,sticky='nsew'); self.grid_rowconfigure(3,weight=1)
        for name in ('Overview','IR & optimization','Tokens & instructions'): self.tabs.add(name)
        self._textbox(self.tabs.tab('Overview'),0,'AST tree',0)
        self._textbox(self.tabs.tab('Overview'),0,'Symbol table',1)
        self._textbox(self.tabs.tab('IR & optimization'),0,'Intermediate code · before optimization',0)
        self._textbox(self.tabs.tab('IR & optimization'),0,'Optimized code',1)
        self._textbox(self.tabs.tab('Tokens & instructions'),0,'Tokens',0)
        self._textbox(self.tabs.tab('Tokens & instructions'),0,'Generated instructions',1)
        self.set_state(None,'Waiting for compilation')
    def _textbox(self,parent,row,title,col):
        panel=ctk.CTkFrame(parent,fg_color=PANEL_RAISED,corner_radius=10); panel.grid(row=row,column=col,padx=6,pady=8,sticky='nsew')
        parent.grid_columnconfigure(col,weight=1); parent.grid_rowconfigure(row,weight=1)
        ctk.CTkLabel(panel,text=title,anchor='w',font=('Segoe UI',12,'bold')).grid(row=0,column=0,padx=10,pady=(8,4),sticky='ew')
        box=ctk.CTkTextbox(panel,font=('Cascadia Code',11),fg_color=PANEL,border_width=0,wrap='none'); box.grid(row=1,column=0,padx=8,pady=(0,8),sticky='nsew'); panel.grid_columnconfigure(0,weight=1); panel.grid_rowconfigure(1,weight=1)
        setattr(self,self._attr(title),box)
    @staticmethod
    def _attr(title): return {'AST tree':'ast_view','Symbol table':'symbol_view','Intermediate code · before optimization':'ir_before_view','Optimized code':'ir_after_view','Tokens':'tokens_view','Generated instructions':'instructions_view'}[title]
    def _write(self,widget,text):
        widget.configure(state='normal'); widget.delete('1.0','end'); widget.insert('1.0',text or '—'); widget.configure(state='disabled')
    def set_state(self,failed_phase=None,message=None):
        states=phase_states(failed_phase)
        for key,(card,label) in self.phase_cards.items():
            state=states[key]; color={'success':ACCENT,'failed':ERROR,'pending':MUTED}[state]
            card.configure(border_color=color if state!='pending' else OUTLINE)
            label.configure(text={'success':'● COMPLETE','failed':'● FAILED','pending':'● WAITING'}[state],text_color=color)
        if message is not None: self.summary.configure(text=message,text_color=ERROR if failed_phase in ('lexer','parser','semantic','optimizer','codegen') else MUTED)
    def show_result(self,result):
        self.set_state('success',f"Compilation successful · {len(result.tokens)-1} tokens · {len(result.intermediate)} IR operations · {len(result.instructions)} instructions")
        self._write(self.ast_view,result.ast_text)
        self._write(self.symbol_view,'NAME                 TYPE\n'+'─'*38+'\n'+'\n'.join(f"{n:<20} {item['type']}" for n,item in result.symbols.items()))
        self._write(self.ir_before_view,'\n'.join(f'{i:03}  {op}' for i,op in enumerate(result.intermediate)))
        self._write(self.ir_after_view,'\n'.join(f'{i:03}  {op}' for i,op in enumerate(result.optimized)))
        self._write(self.tokens_view,'\n'.join(map(str,result.tokens)))
        self._write(self.instructions_view,'\n'.join(f'{i:03}  {op}' for i,op in enumerate(result.instructions)))
    def show_failure(self,error):
        phase=getattr(error,'phase',None)
        self.set_state(phase,str(error))
        for attr in ('ast_view','symbol_view','ir_before_view','ir_after_view','tokens_view','instructions_view'):
            self._write(getattr(self,attr),'Not produced: compilation stopped before this result.')
        if phase in ('lexer','parser','semantic'): self.tabs.set('Overview' if phase=='semantic' else 'Tokens & instructions')

def format_result(result): return f"{len(result.tokens)-1} tokens · {len(result.intermediate)} IR instructions"
