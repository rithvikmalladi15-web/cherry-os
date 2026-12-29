import re,json,glob,os
RT=r'''
const get=(sc,p)=>p.trim().split('.').reduce((o,k)=>o==null?o:o[k],sc);
const fill=(s,sc)=>s.replace(/\{\{([^}]*)\}\}/g,(m,p)=>{const v=get(sc,p);return v==null?'':v});
function walk(n,sc){
 if(n.nodeType===3){n.textContent=fill(n.textContent,sc);return}
 if(n.nodeType!==1)return;
 const t=n.localName;
 if(t==='sc-if'){const v=get(sc,n.getAttribute('value').replace(/[{}]/g,''));const kids=v?[...n.childNodes]:[];n.replaceWith(...kids);kids.forEach(k=>walk(k,sc));return}
 if(t==='sc-for'){const l=get(sc,n.getAttribute('list').replace(/[{}]/g,''))||[],as=n.getAttribute('as'),out=[];for(const it of l){const s=Object.assign({},sc,{[as]:it});for(const c of n.childNodes){const k=c.cloneNode(true);out.push([k,s])}}n.replaceWith(...out.map(o=>o[0]));out.forEach(o=>walk(o[0],o[1]));return}
 for(const a of [...n.attributes]) if(a.value.includes('{{') && !a.name.startsWith('on')) n.setAttribute(a.name,fill(a.value,sc));
 [...n.childNodes].forEach(c=>walk(c,sc));
}
'''
for f in glob.glob('project/*.dc.html'):
    s=open(f).read()
    body=s[s.index('<x-dc>')+6:s.index('</x-dc>')]
    helm=''
    m=re.search(r'<helmet>(.*?)</helmet>',body,re.S)
    if m: helm=m.group(1); body=body.replace(m.group(0),'')
    sm=re.search(r'<script[^>]*data-dc-script[^>]*>(.*?)</script>',s,re.S)
    cls=sm.group(1) if sm else 'class Component extends DCLogic{}'
    out=f'<!DOCTYPE html><meta charset="utf-8">{helm}<style>body{{margin:0}}</style><div id="r">{body}</div><script>class DCLogic{{constructor(){{this.props={{}}}}setState(){{}}}}{RT}{cls}\nconst c=new Component();walk(document.getElementById("r"),c.renderVals?c.renderVals():{{}});</script>'
    open('shot/'+os.path.basename(f).replace('.dc.html','.html'),'w').write(out)
d=open('shot/Desktop.html').read().replace('walk(document','c.state.cc=true;c.state.menu=false;walk(document')
open('shot/DesktopCC.html','w').write(d)
