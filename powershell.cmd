@echo off
"c:\Program Files\Git\cmd\git.exe" add -A
"c:\Program Files\Git\cmd\git.exe" commit -m "feat(ai): AI Provider Failover, Diagnostics, and Recovery v1"
"c:\Program Files\Git\cmd\git.exe" push origin semantic-memory
c:\Users\kunal\AppData\Local\Python\pythoncore-3.14-64\python.exe -c "import os; os.remove('powershell.cmd')"
