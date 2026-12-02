import re, subprocess
from pathlib import Path
s=Path('launcher.c').read_text()
groups={x:[] for x in ('kernel32','user32','winhttp','bcrypt')}
for name,args in re.findall(r'I\s+\w+\s+C\s+(\w+)\(([^;]*)\);',s):
    g='winhttp' if name.startswith('WinHttp') else 'bcrypt' if name.startswith('BCrypt') else 'user32' if name=='MessageBoxW' else 'kernel32'
    n=0 if args=='void' else 4*len(args.split(','))
    groups[g].append(f' _{name}@{n} == {name}')
for g,lines in groups.items():
    Path(g+'.def').write_text('LIBRARY '+g+'.dll\nEXPORTS\n'+'\n'.join(lines)+'\n')
    subprocess.run(['lld-link','/lib','/def:'+g+'.def','/machine:x86','/out:'+g+'.lib'],check=True)
subprocess.run(['clang','--target=i686-pc-windows-msvc','-march=i386','-O2','-ffreestanding','-fno-stack-protector','-fno-builtin','-c','launcher.c','-o','launcher.obj'],check=True)
subprocess.run(['lld-link','/entry:mainCRTStartup','/subsystem:windows,6.01','/nodefaultlib','/machine:x86','/out:LittleKeysLauncher.exe','launcher.obj',*[g+'.lib' for g in groups]],check=True)
