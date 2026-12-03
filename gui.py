"""Graphical Free Will Laboratory. Run with python3 gui.py."""
import tkinter as tk
from tkinter import ttk
import random
from experiments import scenario, available, intention, override
from sandbox import create_universe
from direction import Direction

MODES = [
 ('Determinism', 'Can the future be predicted?', 'Predict, animate and rewind the same universe. Hard determinists and compatibilists disagree about whether determined choices can be free.'),
 ('Indeterminism', 'Does chance create freedom?', 'Each trial starts from the same stored state, but uses external randomness. This models unpredictability, not proof of metaphysical indeterminism.'),
 ('Libertarian free will', 'Could I have chosen otherwise?', 'Choose an alternative to the predicted action. Your input is an extra cause, not proof that the agent itself has libertarian freedom.'),
 ('Compatibilism', 'Can a determined choice be free?', 'Compare an agent sharing energy according to its motivations with the same agent forced to move away. Neither establishes consciousness.'),
 ('Moral responsibility', 'Are we responsible for our motivations?', 'Change an assigned personality trait and compare outcomes. The agent did not choose its original traits. What justifies blame?'),
 ('Hard incompatibilism', 'Is causation or chance enough?', 'Compare rule-based, chance-based and externally selected actions. Hard incompatibilists question whether any supplies the control needed for basic-desert responsibility.'),
 ('Universe sandbox', 'Explore the world', 'Watch agents explore, eat and interact. Predict or rewind their history.')]
BG='#101827'; PANEL='#1b283a'; INK='#edf3fa'; MUTED='#a9bbcf'; ACCENT='#68d9bb'

class Lab:
    def __init__(self, root):
        self.root=root; root.title('Free Will Laboratory'); root.geometry('1150x850'); root.minsize(850,720); root.configure(bg=BG)
        style=ttk.Style(); style.theme_use('clam'); style.configure('TButton',padding=7,background='#30465d',foreground=INK); style.map('TButton',background=[('active','#42617d')]); style.configure('TCombobox',padding=4)
        self.job=None; self.mode=0
        side=tk.Frame(root,bg=PANEL,padx=16,pady=20); side.pack(side='left',fill='y')
        self.label(side,'FREE WILL\nLABORATORY',20,ACCENT).pack(anchor='w',pady=(0,20))
        for i,(name,_,_) in enumerate(MODES):
            ttk.Button(side,text=name,command=lambda i=i:self.select(i)).pack(fill='x',pady=4)
        self.label(side,'● Agent 1   ● Agent 2\n◆ Food    × Inactive',11,MUTED).pack(anchor='w',pady=20)
        self.body=tk.Frame(root,bg=BG,padx=20,pady=14); self.body.pack(side='left',fill='both',expand=True)
        self.select(0)
    def label(self,parent,text,size=12,color=INK,**kw):
        return tk.Label(parent,text=text,bg=parent.cget('bg'),fg=color,font=('TkDefaultFont',size),justify='left',**kw)
    def cancel(self):
        if self.job is not None: self.root.after_cancel(self.job); self.job=None
    def select(self,i):
        self.cancel(); self.mode=i
        for w in self.body.winfo_children(): w.destroy()
        name,q,desc=MODES[i]; self.label(self.body,name,24,ACCENT).pack(anchor='w'); self.label(self.body,q,16).pack(anchor='w',pady=4)
        intro=self.label(self.body,desc,11,MUTED,wraplength=700); intro.pack(anchor='w',fill='x',pady=(0,8))
        self.body.bind('<Configure>',lambda e:intro.configure(wraplength=max(300,e.width-45)))
        self.u=create_universe() if i==6 else scenario('share' if i==3 else 'steal' if i==4 else 'choice')
        self.base=self.u.clone(); self.pred=None; self.other=None
        self.controls=tk.Frame(self.body,bg=BG); self.controls.pack(fill='x')
        self.count=tk.IntVar(value=5); self.trait=tk.IntVar(value=20); self.direction=tk.StringVar(value='LEFT')
        if i in (0,6):
            self.label(self.controls,'Ticks').pack(side='left'); ttk.Spinbox(self.controls,from_=1,to=30,textvariable=self.count,width=4).pack(side='left',padx=5)
            self.btn('Predict',self.predict); self.btn('Run',self.run); self.btn('Rewind to start',self.rewind)
            if i==0:self.btn('Replay & verify',self.replay)
        elif i==1:self.btn('Run 10 chance trials',self.chance)
        elif i in (2,5):
            opts=[d.name for d in available(self.u,self.u.agents[0])]; self.direction.set('RIGHT' if 'RIGHT' in opts else opts[0]); ttk.Combobox(self.controls,values=opts,textvariable=self.direction,state='readonly',width=8).pack(side='left'); self.btn('Compare choices',self.compare_choices)
        elif i==3:self.btn('Compare autonomous / forced',self.compare_choices)
        elif i==4:
            self.label(self.controls,'New aggression').pack(side='left'); tk.Scale(self.controls,from_=0,to=100,orient='horizontal',variable=self.trait,bg=BG,fg=INK,highlightthickness=0,length=170).pack(side='left'); self.btn('Compare outcomes',self.compare_choices)
        self.btn('Reset',lambda:self.select(i))
        self.boards=tk.Frame(self.body,bg=BG); self.boards.pack(fill='both',expand=True,pady=8)
        self.canvases=[]
        for _ in range(2):
            c=tk.Canvas(self.boards,bg=PANEL,highlightthickness=0,width=280,height=300); c.pack(side='left',fill='both',expand=True,padx=4); c.bind('<Configure>',lambda e:self.draw()); self.canvases.append(c)
        self.status=self.label(self.body,'',11,ACCENT,wraplength=700); self.status.pack(fill='x',anchor='w')
        self.log=tk.Text(self.body,height=5,bg=PANEL,fg=INK,relief='flat',wrap='word',font=('TkDefaultFont',11)); self.log.pack(fill='x',pady=5); self.log.configure(state='disabled')
        self.label(self.body,'Your reflection (optional)',11,MUTED).pack(anchor='w'); self.reflection=ttk.Entry(self.body); self.reflection.pack(fill='x'); self.draw(); self.message('Initial intention: '+intention(self.u,self.u.agents[0]))
    def btn(self,text,fn): ttk.Button(self.controls,text=text,command=fn).pack(side='left',padx=3,pady=4)
    def message(self,s):
        self.log.configure(state='normal'); self.log.insert('end',s+'\n'); self.log.see('end'); self.log.configure(state='disabled')
    def draw(self):
        if len(self.canvases)!=2:return
        for c,u,title in zip(self.canvases,[self.u,self.other or self.pred],['Actual / baseline','Comparison / prediction']):
            c.delete('all'); w=c.winfo_width(); h=c.winfo_height(); c.create_text(w/2,18,text=title,fill=ACCENT,font=('TkDefaultFont',12,'bold'))
            if u is None: c.create_text(w/2,h/2,text='Run an experiment\nto compare outcomes',fill=MUTED,justify='center'); continue
            c.create_text(w/2,40,text=f'Tick {u.tick}',fill=INK)
            cell=max(8,min((w-28)/u.width,(h-120)/u.height)); x0=(w-cell*u.width)/2; y0=55
            for y,row in enumerate(u.world):
                for x,v in enumerate(row):
                    l=x0+x*cell;t=y0+y*cell;c.create_rectangle(l+1,t+1,l+cell-1,t+cell-1,fill='#26384c',outline='')
                    if v=='F':c.create_text(l+cell/2,t+cell/2,text='◆',fill=ACCENT,font=('TkDefaultFont',max(8,int(cell*.35))))
            for a in u.agents:
                x,y=a.position;l=x0+x*cell;t=y0+y*cell; c.create_oval(l+cell*.15,t+cell*.15,l+cell*.85,t+cell*.85,fill=('#63b3ed' if a.agentID==1 else '#f6ad72') if a.alive else '#697586',outline=''); c.create_text(l+cell/2,t+cell/2,text=str(a.agentID) if a.alive else '×',fill=BG,font=('TkDefaultFont',max(8,int(cell*.3)),'bold'))
            for j,a in enumerate(u.agents):c.create_text(w/2,y0+cell*u.height+15+j*18,text=f'Agent {a.agentID}  Energy {a.energy}  Hunger {a.hunger}',fill=INK,font=('TkDefaultFont',10))
    def n(self):
        try:return max(1,min(30,self.count.get()))
        except (ValueError,tk.TclError):return 5
    def predict(self):
        self.cancel(); self.pred=self.u.predictFuture(self.n()); self.other=None; self.draw(); self.message(f'Prediction ready for tick {self.pred.tick}. Original unchanged.')
    def run(self):
        self.cancel(); n=self.n(); self.start=self.u.tick; self.animate(n)
    def animate(self,n):
        if n==0:
            self.job=None
            if self.pred and self.pred.tick==self.u.tick:self.message('Prediction matches: '+str(self.pred.getState()==self.u.getState()))
            return
        self.u.runAutonomousTick(); self.draw(); self.job=self.root.after(350,lambda:self.animate(n-1))
    def rewind(self):
        self.cancel(); self.u.rewind(0); self.draw(); self.message('Rewound to tick 0.')
    def replay(self):
        self.cancel(); n=self.n(); original=self.base.predictFuture(n); self.u=self.base.clone(); self.pred=original; self.other=None; self.message('Replaying identical initial conditions.'); self.animate(n)
    def chance(self):
        rng=random.SystemRandom(); self.u=self.base.clone(); self.other=None; self.pred=self.base.predictFuture(1); self.message('Ten independent trials from tick 0:')
        for i in range(10):
            trial=self.base.clone(); d=rng.choice(available(trial,trial.agents[0])); override(trial,d); self.message(f'{i+1}: {d.name} → {trial.agents[0].position}'); self.other=trial
        self.u=self.pred; self.draw(); self.message('Left: rule-based outcome. Right: final chance trial.')
    def compare_choices(self):
        self.u=self.base.predictFuture(1); self.other=self.base.clone(); self.pred=None
        if self.mode==4:
            self.other.agents[0].personality['aggression']=self.trait.get(); self.message('Changed intention: '+intention(self.other,self.other.agents[0])); self.other.runAutonomousTick()
        else:
            d=Direction.LEFT if self.mode==3 else Direction[self.direction.get()]; override(self.other,d); self.message('External action: '+d.name)
            if self.mode==5:
                r=random.SystemRandom().choice(available(self.base,self.base.agents[0])); self.message('Chance-based alternative: '+r.name)
        self.draw(); self.message('Left: autonomous baseline. Right: modified outcome.'); self.message('Agent 1 positions: '+str(self.u.agents[0].position)+' vs '+str(self.other.agents[0].position))

if __name__=='__main__':
    root=tk.Tk(); Lab(root); root.mainloop()
