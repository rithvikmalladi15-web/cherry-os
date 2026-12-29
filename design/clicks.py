import re,subprocess
def logic(f): return re.search(r'<script[^>]*data-dc-script[^>]*>(.*?)</script>',open(f).read(),re.S).group(1)
base="class DCLogic{constructor(){this.props={}}setState(o){Object.assign(this.state,typeof o==='function'?o(this.state):o)}}\n"
def run(f,test):
    js=base+logic(f)+"\nconst c=new Component(),v=()=>c.renderVals(),out=[];const ok=(n,x)=>out.push((x?'ok   ':'FAIL ')+n);\n"+test+"\nout.join('\\n')"
    p=subprocess.run(['osascript','-l','JavaScript','-e',js],capture_output=True,text=True); print(f); print(p.stdout or p.stderr)
run('project/Welcome.dc.html','''
ok('home',v().home);v().start();ok('lets go',v().steps);v().flip();v().accents[2].pick();ok('theme applies',v().bg==='#E9EBF0'&&v().accent==='#1F6FD0');
v().launch();ok('launch says so',v().opened!=='');v().nav[2].go();ok('nav',v().docs&&v().opened==='');v().toggleStartup();ok('startup toggle',!v().startup);''')
run('project/Desktop.dc.html','''
const e={target:{value:'game'}};v().search(e);ok('search filters',v().app_GameHub&&!v().app_Files&&!v().none);v().search({target:{value:'zzz'}});ok('no match',v().none);
v().toggleMenu();v().toggleMenu();ok('menu reopens cleared',v().q==='');
v().toggleCal();ok('calendar',v().calOpen);v().toggleCC();ok('cc closes calendar',!v().calOpen);
v().openFiles();v().toggleFiles();ok('minimize',!v().filesOpen&&v().filesTask);v().toggleFiles();ok('restore',v().filesOpen);
v().maxFiles();ok('maximize',v().fw==='1424px');v().closeFiles();v().openFiles();ok('reopen normal',v().fw==='700px');
v().showDesktop();ok('show desktop',!v().filesOpen);v().set_vol({target:{value:'25'}});ok('volume',v().vol===25);''')
