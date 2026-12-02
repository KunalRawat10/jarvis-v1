import subprocess, time, os, sys, csv, io

print('Step1: import-time profiling (may take a few seconds)')
try:
    p = subprocess.run(['python','-X','importtime','-c','import main'], capture_output=True, text=True, timeout=120)
    print('--- IMPORTTIME (stderr) ---')
    print(p.stderr)
    print('--- IMPORTTIME (stdout) ---')
    print(p.stdout)
except Exception as e:
    print('IMPORTTIME_FAILED', e)

# Step 2: launch main.py and sample stats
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
print('LAUNCHED PID:'+str(p.pid))
start=time.time()
listening_time=None
startup_ready_time=None
samples=[]
# sample for up to 25 seconds
for i in range(100):
    time.sleep(0.25)
    t=time.time()-start
    # read out file
    s=''
    try:
        s=open(out,'r',encoding='utf-8',errors='ignore').read()
    except:
        s=''
    if startup_ready_time is None and ('Jarvis started.' in s or 'Jarvis v1.0.1' in s or 'Listening...' in s or '🤖' in s):
        startup_ready_time=t
    if listening_time is None and 'Listening...' in s:
        listening_time=t
    # tasklist for mem
    try:
        tl=subprocess.run(['tasklist','/FI',f'PID eq {p.pid}','/FO','CSV'],capture_output=True,text=True,timeout=2)
        mem='N/A'
        if tl.stdout:
            lines=[l.strip() for l in tl.stdout.splitlines() if l.strip()]
            if len(lines)>=2:
                reader=csv.reader(io.StringIO('\n'.join(lines)))
                rows=list(reader)
                if len(rows)>=2:
                    mem=rows[1][4]
        # wmic cpu percent
        cpu='N/A'
        try:
            wm=subprocess.run(['wmic','path','Win32_PerfFormattedData_PerfProc_Process','where',f'IDProcess={p.pid}','get','PercentProcessorTime'],capture_output=True,text=True,timeout=2)
            if wm.stdout:
                lines=[l.strip() for l in wm.stdout.splitlines() if l.strip()]
                if len(lines)>=2:
                    cpu=lines[1]
        except Exception:
            cpu='WMIC_FAIL'
        samples.append((round(t,3),mem,cpu))
    except Exception as e:
        samples.append((round(t,3),'TASKLIST_FAIL',str(e)))
    # break early if listening and 5s after listening
    if listening_time and (t-listening_time)>5:
        break
# terminate
try:
    p.terminate()
    p.wait(timeout=5)
    print('Terminated')
except Exception as e:
    print('TerminateFailed',e)
FOUT.close(); FERR.close()
# report
print('\n--- Results ---')
print('Startup ready time (s):', startup_ready_time)
print('Listening time (s):', listening_time)
print('\nSamples (time_s, mem_str, cpu)')
for s in samples:
    print(s)
# top processes by memory
try:
    tl2=subprocess.run(['tasklist','/FO','CSV'],capture_output=True,text=True,timeout=10)
    rows=list(csv.reader(io.StringIO(tl2.stdout)))
    proc_rows=[]
    for r in rows[1:]:
        name=r[0]; pid=r[1]; mem=r[4]
        num=''.join(ch for ch in mem if ch.isdigit())
        if num:
            try: v=int(num)
            except: v=0
        else:
            v=0
        proc_rows.append((v,name,pid,mem))
    proc_rows.sort(reverse=True)
    print('\nTop 10 processes by memory (K):')
    for v,name,pid,mem in proc_rows[:10]:
        print(name,pid,mem)
except Exception as e:
    print('TopProcFailed',e)
