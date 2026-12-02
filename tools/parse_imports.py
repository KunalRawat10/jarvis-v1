import re
p=r'c:\Users\kunal\AppData\Roaming\Code\copilot-terminal-output\copilot-terminal-output-a1dc60d4-f9f9-4042-aa2c-8297226bddf0.txt'
with open(p,encoding='utf-8',errors='ignore') as f:
    lines=f.read().splitlines()
items=[]
for l in lines:
    m=re.search(r"import time:\s*(\d+) \|\s*(\d+) \|\s*(.+)$", l)
    if m:
        own=int(m.group(1).strip())
        cum=int(m.group(2).strip())
        mod=m.group(3).strip()
        items.append((cum,own,mod))
items.sort(reverse=True)
for cum,own,mod in items[:12]:
    print(f"{cum} cumulative | {own} own | {mod}")
