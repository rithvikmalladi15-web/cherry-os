import re,glob,subprocess
for f in sorted(glob.glob('project/*.dc.html')):
    s=open(f).read()
    js=re.search(r'data-dc-script[^>]*>(.*?)</script>',s,re.S).group(1)
    loops=set(re.findall(r'as="(\w+)"',s))
    holes=sorted({h for h in re.findall(r'\{\{\s*([\w.$]+)\s*\}\}',s) if h.split('.')[0] not in loops and h not in('true','false')})
    prog="class DCLogic{constructor(){this.props={}}setState(o){Object.assign(this.state,o)}};"+js+";var v=new Component().renderVals();"+f"{holes}.filter(h=>!(h in v)).join(',')||'none'"
    r=subprocess.run(['osascript','-l','JavaScript','-e',prog],capture_output=True,text=True)
    print(f,'missing:',r.stdout.strip() or r.stderr.strip())
