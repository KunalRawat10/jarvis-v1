import subprocess, time, os
out='startup_out.txt'
err='startup_err.txt'
for f in (out,err):
    try:
        if os.path.exists(f): os.remove(f)
    except: pass
FOUT=open(out,'wb')
FERR=open(err,'wb')
env=os.environ.copy(); env['PYTHONIOENCODING']='utf-8'
p=subprocess.Popen(['python','-u','main.py'],stdout=FOUT,stderr=FERR,cwd='.',env=env)
print('PID',p.pid)
start=time.time()
listening=False
startup_ready=False
for _ in range(120):
    time.sleep(0.25)
    s=''
    try:
        s=open(out,'r',encoding='utf-8',errors='ignore').read()
    except:
        s=''
    if (not startup_ready) and ('Jarvis started.' in s or 'Jarvis v1.0.1' in s):
        startup_ready=True
        t_startup=time.time()-start
    if (not listening) and ('Listening...' in s):
        listening=True
        t_listening=time.time()-start
        break
# sample tasklist
mem='N/A'
cpu='N/A'
if startup_ready or listening:
    try:
        tl=subprocess.run(['tasklist','/FI',f'PID eq {p.pid}','/FO','CSV'],capture_output=True,text=True,timeout=5)
        print('TASKLIST:',tl.stdout)
        if tl.stdout:
            lines=[l.strip() for l in tl.stdout.splitlines() if l.strip()]
            if len(lines)>=2:
                cols=lines[1].split(',')
                mem=cols[4].strip('"')
    except Exception as e:
        print('tasklist failed',e)
    try:
        wm=subprocess.run(['wmic','path','Win32_PerfFormattedData_PerfProc_Process','where',f'IDProcess={p.pid}','get','PercentProcessorTime'],capture_output=True,text=True,timeout=5)
        print('WMIC:',wm.stdout)
        if wm.stdout:
            lines=[l.strip() for l in wm.stdout.splitlines() if l.strip()]
            if len(lines)>=2:
                cpu=lines[1].strip()
    except Exception as e:
        print('wmic failed',e)
# cleanup
try:
    p.terminate()
    p.wait(timeout=5)
except Exception as e:
    print('terminate failed',e)
FOUT.close(); FERR.close()
print('RESULTS:')
print('startup_ready_s', globals().get('t_startup',None))
print('listening_s', globals().get('t_listening',None))
print('mem',mem)
print('cpu_percent',cpu)
