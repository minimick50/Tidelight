# dead.py : functions, constants and variables that nothing uses any more
import re,glob,os
src={f:open(f).read() for f in glob.glob('/home/user/tidelight/scripts/**/*.gd',recursive=True)}
game={f:t for f,t in src.items() if '/test/' not in f}
allg='\n'.join(game.values()); alls='\n'.join(src.values())
from collections import Counter
code=Counter(re.findall(r'\w+',re.sub(r'#[^\n]*','',allg))); every=Counter(re.findall(r'\w+',alls))
out=[]
for f,t in game.items():
    b=os.path.basename(f)
    for m in re.finditer(r'^\s*(?:static )?(func|signal|const|var|static var) +(\w+)',t,re.M):
        k,n=m[1],m[2]
        if n.startswith('_') and n in('_ready','_process','_physics_process','_input','_unhandled_input','_draw','_exit_tree','_enter_tree','_notification','_init','_gui_input','_get_minimum_size','_make_custom_tooltip','_has_point'): continue
        if code[n]<=1:
            t_only=every[n]>1
            out.append((b,k,n,'tests only' if t_only else 'NOWHERE'))
for o in out: print(*o)
