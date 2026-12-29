import json, re
R = 'project'
FONTS = 'https://fonts.googleapis.com/css2?family=Ubuntu+Mono:wght@400;700&family=Ubuntu:wght@300;400;500;700&display=swap'

# ---------- shared style (radius and row spacing follow Colloid / Mint-L values)
CSS = """
body{margin:0}
*{box-sizing:border-box}
.ui{--bg:#1B1E25;--surf:#232730;--raise:#2C313C;--line:#3A404D;--text:#E6E8EC;--muted:#A9B0BF;--accent:#D2042D;--r:6px;--rc:3px;font:400 14px/1.45 'Ubuntu',system-ui,sans-serif;color:var(--text)}
h1,h2,h3,.d{margin:0}
h1{font-size:20px;font-weight:500;line-height:1.25}h2{font-size:16px;font-weight:700}h3{font-size:14px;font-weight:700}
.mono{font-family:'Ubuntu Mono',ui-monospace,monospace;font-size:13px}
.muted{color:var(--muted)}
button{font:inherit;color:inherit;cursor:pointer;background:none;border:0;padding:0;text-align:left}
button:focus-visible,input:focus-visible{outline:2px solid #FF7A8C;outline-offset:1px}
.btn{background:var(--raise);border:1px solid var(--line);border-radius:var(--rc);padding:4px 16px;min-height:32px;text-align:center}
.btn:hover{border-color:var(--muted)}
.btn.go{background:var(--accent);border-color:var(--accent);color:#F4F5F7}
.win{background:var(--surf);border:1px solid var(--line);border-radius:var(--r);box-shadow:0 8px 24px rgba(0,0,0,.28);overflow:hidden;display:flex;flex-direction:column}
.bar{display:flex;align-items:center;gap:10px;height:40px;padding:0 8px 0 16px;background:var(--bg);border-bottom:1px solid var(--line);flex:none}
.bar b{flex:1;text-align:center;font-weight:500}
.wb{width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:var(--raise);font-size:12px;line-height:1;flex:none}
.wb.x:hover{background:var(--accent)}
.item{display:flex;align-items:center;gap:12px;width:100%;min-height:32px;padding:4px 12px;border-radius:var(--rc)}
.item:hover{background:var(--raise)}
.item.on{background:var(--raise);font-weight:700}
.group{border-top:1px solid var(--line);border-bottom:1px solid var(--line);flex:none}
.row{display:flex;align-items:center;gap:16px;min-height:48px;padding:8px 0}
.row+.row{border-top:1px solid var(--line)}
.row .t{flex:1;min-width:0}
.sw{appearance:none;width:38px;height:22px;margin:0;border-radius:11px;background:var(--raise);border:1px solid var(--line);position:relative;cursor:pointer;flex:none}
.sw::after{content:'';position:absolute;width:16px;height:16px;top:2px;left:2px;border-radius:50%;background:#C6CBD6}
.sw:checked{background:var(--accent);border-color:var(--accent)}
.sw:checked::after{left:18px;background:#E6E8EC}
input[type=range]{appearance:none;flex:1;min-width:0;margin:0;height:4px;border-radius:2px;cursor:pointer}
input[type=range]::-webkit-slider-thumb{appearance:none;width:14px;height:14px;border-radius:50%;background:#E6E8EC;border:2px solid var(--muted)}
.seg{display:flex;gap:2px;background:var(--bg);border:1px solid var(--line);border-radius:var(--rc);padding:2px}
.seg button{flex:1;text-align:center;padding:4px 10px;border-radius:var(--rc);white-space:nowrap}
button,.item,.row,.ui{transition:background-color .15s ease,border-color .15s ease,color .15s ease}
.btn:active,.wb:active,.pin:active{transform:scale(.96)}
.sw,.sw::after{transition:left .18s ease,background-color .18s ease,border-color .18s ease}
@keyframes pop{from{opacity:0;transform:translateY(10px) scale(.98)} to{opacity:1;transform:none} }
@keyframes enter{from{opacity:0;transform:translateX(12px)} to{opacity:1;transform:none} }
@keyframes rise{from{opacity:0;transform:translateY(16px) scale(.9)} to{opacity:1;transform:none} }
.pop{animation:pop .18s ease-out}
.enter{animation:enter .25s ease-out}
.rise{animation:rise .5s cubic-bezier(.2,.8,.2,1)}
@media (prefers-reduced-motion:reduce){ *,*::after{animation:none!important;transition:none!important} }
"""

def ic(n, s=18):
    P = {
     'folder':'<path d="M3 6.5A1.5 1.5 0 014.5 5H9l2 2.5h8.5A1.5 1.5 0 0121 9v9a1.5 1.5 0 01-1.5 1.5h-15A1.5 1.5 0 013 18z"/>',
     'globe':'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
     'term':'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 10l3 2.5L7 15M12.5 15H17"/>',
     'bag':'<path d="M5 8h14l-1 12H6zM9 8a3 3 0 016 0"/>',
     'gear':'<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
     'chip':'<rect x="7" y="7" width="10" height="10" rx="1.5"/><path d="M10 3v4M14 3v4M10 17v4M14 17v4M3 10h4M3 14h4M17 10h4M17 14h4"/>',
     'pad':'<path d="M7 8h10a4 4 0 014 4l-.6 4a2 2 0 01-3.5 1l-2-2H9.100l-2 2a2 2 0 01-3.500-1L3 12a4 4 0 014-4zM8 10.500v3M6.500 12h3M16 12h.01"/>',
     'shield':'<path d="M12 3l8 3v6c0 4.500-3.200 7.800-8 9-4.800-1.200-8-4.500-8-9V6z"/>',
     'eye':'<path d="M3 12s3.500-6 9-6 9 6 9 6-3.500 6-9 6-9-6-9-6z"/><circle cx="12" cy="12" r="2.500"/>',
     'search':'<circle cx="11" cy="11" r="6.500"/><path d="M16 16l4.500 4.500"/>',
     'sliders':'<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>',
     'wifi':'<path d="M3 9.500a13 13 0 0118 0M6 13a8.500 8.500 0 0112 0M9.200 16.400a4 4 0 015.600 0M12 19.500h.01"/>',
     'vol':'<path d="M4 9.500h3L12 6v12l-5-3.500H4zM16 9a4.500 4.500 0 010 6"/>',
     'lock':'<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/>',
     'power':'<path d="M12 3v8M7 6.500a8 8 0 1010 0"/>',
     'back':'<path d="M14 6l-6 6 6 6"/>','fwd':'<path d="M10 6l6 6-6 6"/>',
     'warn':'<path d="M12 4l9 16H3zM12 10v4M12 17h.01"/>',
     'undo':'<path d="M9 7L4 12l5 5M4 12h10a6 6 0 016 6"/>',
     'disk':'<rect x="3" y="7" width="18" height="10" rx="2"/><path d="M7 12h.01M11 12h6"/>',
    }
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none">{P[n]}</svg>'

def logo(s, c='#D2042D'):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 48 48" aria-hidden="true" style="flex:none"><path d="M40.5 14.5L24 5L7.5 14.5v19L24 43l16.5-9.5" fill="none" stroke="{c}" stroke-width="9"/></svg>'

def folder(s=46):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 48 48" aria-hidden="true"><path d="M4 11a4 4 0 014-4h10l5 5h17a4 4 0 014 4v4H4z" style="fill:var(--line)"/><rect x="4" y="16" width="40" height="25" rx="4" style="fill:var(--muted)"/></svg>'

def page(name, title, body, w, h, script='', css=''):
    script = script or 'class Component extends DCLogic { renderVals(){ return {}; } }'
    open(f'{R}/{name}', 'w').write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="{FONTS}">
<style>{CSS}{css}</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
{script}
</script>
</body>
</html>
''')

WIN_BTNS = '<span class="wb" aria-hidden="true">&#8211;</span><span class="wb" aria-hidden="true">&#9633;</span>'
def close(h=''): return f'<button class="wb x" aria-label="Close"{h}>&#215;</button>'
def sw(label, on=True): return f'<input type="checkbox" class="sw" aria-label="{label}" {"checked" if on else ""}>'
def row(title, sub='', ctl='', icon=''):
    s = f'<div class="muted" style="font-size:13px">{sub}</div>' if sub else ''
    return f'<div class="row">{ic(icon) if icon else ""}<div class="t"><div>{title}</div>{s}</div>{ctl}</div>'
def group(*rows): return '<div class="group">' + ''.join(rows) + '</div>'

# ---------- Control Center (used on the desktop and on its own board)
def cch(t): return f'<h3 style="padding:16px 0 4px">{t}</h3>'
def tog(t, on=True): return row(t, ctl=sw(t, on))
def slider(t, k): return f'<label class="row"><span style="width:80px">{t}</span><input type="range" value="{{{{ {k} }}}}" onChange="{{{{ set_{k} }}}}" style="background:linear-gradient(to right,var(--muted) {{{{ {k} }}}}%,var(--line) {{{{ {k} }}}}%)"></label>'
CC = ('<div class="win pop" style="width:344px"><div style="padding:0 16px 8px">'
 + cch('Performance mode') + '<div class="seg" role="group" aria-label="Mode"><sc-for list="{{ modes }}" as="m"><button onClick="{{ m.pick }}" style="background:{{ m.bg }};color:{{ m.fg }}">{{ m.label }}</button></sc-for></div>'
 '<div class="muted" style="font-size:13px;margin:8px 0 0">{{ modeNote }}</div>'
 + cch('Safety and downloads') + tog('Firewall') + tog('Quarantine downloads') + tog('Block ads and trackers')
 + cch('Display and sound') + slider('Volume','vol') + slider('Brightness','bright') + tog('Do Not Disturb', False) +
 '</div><div style="display:flex;justify-content:space-between;gap:8px;padding:12px 16px;border-top:1px solid var(--line);font-size:13px"><span>3 updates ready</span><span class="muted">Backup: yesterday</span></div></div>')

MODES_JS = """const notes={Balanced:'Normal power use and background tasks.',Gaming:'Pauses background tasks until you quit.','Local AI':'Frees memory for local models.'};
const modes=Object.keys(notes).map(l=>({label:l,bg:this.state.mode===l?'var(--raise)':'transparent',fg:'inherit',pick:()=>this.setState({mode:l})}));
const modeNote=notes[this.state.mode];
const vol=this.state.vol??60, bright=this.state.bright??80, set_vol=e=>this.setState({vol:+e.target.value}), set_bright=e=>this.setState({bright:+e.target.value});"""

# ---------- Desktop
CAL = ('<sc-if value="{{ calOpen }}"><div class="win pop" style="position:absolute;right:8px;top:{{ popTop }};bottom:{{ popBottom }};width:296px;padding:16px">'
 '<h3>Tuesday, 29 December</h3><div class="muted" style="font-size:13px;margin-bottom:12px">December 2026</div>'
 '<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:4px;text-align:center;font-size:13px">'
 + ''.join(f'<span class="muted">{d}</span>' for d in ['Mo','Tu','We','Th','Fr','Sa','Su']) + '<span></span>'
 + ''.join(f'<span style="padding:4px 0;border-radius:var(--rc){";background:var(--accent);color:#F4F5F7;font-weight:700" if d==29 else ""}">{d}</span>' for d in range(1,32))
 + '</div><div class="muted" style="border-top:1px solid var(--line);margin-top:12px;padding-top:12px;font-size:13px">No events today</div></div></sc-if>')
FILES = ('<sc-if value="{{ filesOpen }}"><div class="win pop" style="position:absolute;left:{{ fx }};top:{{ fy }};width:{{ fw }};height:{{ fh }};transition:left .2s ease,top .2s ease,width .2s ease,height .2s ease">'
 '<div class="bar"><b>Home</b><button class="wb" aria-label="Minimize" onClick="{{ toggleFiles }}">&#8211;</button><button class="wb" aria-label="Maximize" onClick="{{ maxFiles }}">&#9633;</button>' + close(' onClick="{{ closeFiles }}"') + '</div>'
 f'<div style="display:flex;align-items:center;gap:8px;padding:8px 10px;border-bottom:1px solid var(--line)"><span class="muted">{ic("back")}</span><span class="muted">{ic("fwd")}</span><div class="mono" style="flex:1;background:var(--bg);border:1px solid var(--line);border-radius:var(--rc);padding:4px 10px">/home/you</div><span class="muted">{ic("search")}</span></div>'
 '<div style="display:flex;flex:1;min-height:0"><div style="width:168px;padding:8px;border-right:1px solid var(--line);background:var(--bg)">'
 '<div class="muted" style="padding:4px 12px;font-size:12px;font-weight:700">Places</div>'
 + ''.join(f'<div class="item{" on" if i==0 else ""}">{ic(k,16)}<span>{n}</span></div>' for i,(n,k) in enumerate([('Home','folder'),('Documents','folder'),('Downloads','folder'),('AI Models','chip'),('Games','pad'),('Vault','lock')])) +
 '</div><div style="flex:1;display:grid;grid-template-columns:repeat(4,1fr);align-content:start;gap:18px 8px;padding:18px">'
 + ''.join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px">{folder()}<span>{n}</span></div>' for n in ['Desktop','Documents','Downloads','Music','Pictures','Videos','AI Models','Vault']) +
 '</div></div><div class="muted" style="padding:5px 14px;border-top:1px solid var(--line);font-size:12px">8 folders, [SIZE] free</div></div></sc-if>')

CUSTOM = ('<sc-if value="{{ customOpen }}"><div class="win pop" style="position:absolute;right:24px;top:60px;width:470px;max-height:740px">'
 '<div class="bar"><b>Customize</b><button class="wb" aria-label="Minimize" onClick="{{ toggleCustom }}">&#8211;</button>' + close(' onClick="{{ closeCustom }}"') + '</div>'
 '<div style="padding:4px 16px 12px;overflow:auto"><sc-for list="{{ settings }}" as="s">'
 '<div style="display:flex;align-items:center;gap:12px;padding:7px 0;border-bottom:1px solid var(--line)"><span style="width:112px;flex:none">{{ s.name }}</span>'
 '<div class="seg" style="flex:1;flex-wrap:wrap"><sc-for list="{{ s.opts }}" as="o"><button onClick="{{ o.pick }}" style="background:{{ o.bg }};color:{{ o.fg }};font-size:13px;padding:3px 6px">{{ o.label }}</button></sc-for></div></div></sc-for>'
 '<div class="muted" style="font-size:12px;padding-top:10px">Changes apply at once. Every setting is also a line in <span class="mono">config.toml</span>.</div></div></div></sc-if>')

def app(i, n, sub, cat, click='openFiles'):
    key = re.sub('[^A-Za-z]', '', n)
    return (f'<sc-if value="{{{{ app_{key} }}}}"><button class="item" onClick="{{{{ {click} }}}}">{ic(i)}'
            f'<span style="min-width:0"><span style="display:block;font-weight:500">{n}</span><span class="muted" style="display:block;font-size:12px">{sub}</span></span></button></sc-if>')

MENU = ('<sc-if value="{{ menuOpen }}"><div class="win pop" style="position:absolute;left:8px;top:{{ popTop }};bottom:{{ popBottom }};width:592px;height:520px;flex-direction:row">'
 '<div style="width:52px;background:var(--bg);border-right:1px solid var(--line);display:flex;flex-direction:column;align-items:center;gap:4px;padding:8px 0">'
 + ''.join(f'<button class="fav" aria-label="{l}" title="{l}" onClick="{{{{ {h} }}}}">{ic(i,20)}</button>' for i,l,h in [('globe','Web Browser','closeMenu'),('folder','Files','openFiles'),('term','Terminal','closeMenu'),('bag','Software Manager','closeMenu'),('gear','Cherry Settings','closeMenu')])
 + f'<span style="flex:1"></span><button class="fav" aria-label="Lock" title="Lock">{ic("lock",20)}</button><button class="fav" aria-label="Shut down" title="Shut down">{ic("power",20)}</button></div>'
 '<div style="flex:1;display:flex;flex-direction:column;min-width:0">'
 f'<label style="display:flex;align-items:center;gap:10px;padding:12px 14px;border-bottom:1px solid var(--line)">{ic("search")}<input value="{{{{ q }}}}" onChange="{{{{ search }}}}" placeholder="Search apps, files and settings" aria-label="Search" style="flex:1;background:none;border:0;color:var(--text);font:inherit;outline:0"><span class="mono muted" style="border:1px solid var(--line);border-radius:var(--rc);padding:0 6px">Ctrl K</span></label>'
 '<div style="display:flex;flex:1;min-height:0"><div style="width:180px;padding:8px;background:var(--bg);border-right:1px solid var(--line)"><sc-for list="{{ cats }}" as="c"><button class="item" onClick="{{ c.pick }}" style="background:{{ c.bg }};color:{{ c.fg }}">{{ c.label }}</button></sc-for></div>'
 '<div style="flex:1;padding:8px;overflow:auto">'
 + app('folder','Files','Browse your files','acc') + app('globe','Web Browser','The one you picked','net')
 + app('term','Terminal','Command line','sys') + app('bag','Software Manager','Apps and packs','sys')
 + app('gear','Cherry Settings','Everything about your PC','sys') + app('sliders','Customize','Style, panel, menu','fav','openCustom')
 + app('chip','Cherry AI','Local models on this PC','ai') + app('pad','Game Hub','Steam, Proton, overlay','game')
 + app('shield','Security Center','Firewall, scans, updates','sec') + app('eye','Privacy','Blocking, permissions','priv') +
 '<sc-if value="{{ none }}"><div class="muted" style="padding:16px">No matches. Try another word.</div></sc-if></div></div></div></div></sc-if>')

def pin(i, label, h=''):
    return f'<button class="pin" aria-label="{label}" title="{label}"{h}>{ic(i,20)}</button>'
def task(flag, i, label, h):
    return f'<sc-if value="{{{{ {flag} }}}}"><button class="task" onClick="{{{{ {h} }}}}">{ic(i,16)}<sc-if value="{{{{ labelsOn }}}}"><span>{label}</span></sc-if></button></sc-if>'

PANEL = ('<nav aria-label="Panel" style="position:absolute;left:{{ gap }};right:{{ gap }};top:{{ panelTop }};bottom:{{ panelBottom }};height:{{ ph }};margin:{{ gap }} 0;display:flex;align-items:center;gap:4px;padding:0 8px;background:{{ panelBg }};border-radius:{{ panelR }};border-top:1px solid var(--line)">'
 '<button class="pin" onClick="{{ toggleMenu }}" style="width:auto;padding:0 12px;gap:8px;background:{{ menuBg }}" aria-label="Menu">' + logo(20) + '<sc-if value="{{ menuText }}"><span style="font-weight:700">Menu</span></sc-if></button>'
 + pin('folder','Files',' onClick="{{ openFiles }}"') + pin('globe','Web Browser') + pin('term','Terminal') + pin('bag','Software Manager') +
 '<div style="flex:1;display:flex;justify-content:center;align-items:center;gap:4px;align-self:stretch">'
 + task('filesTask','folder','Home','toggleFiles') + task('customTask','sliders','Customize','toggleCustom') +
 '<span style="width:1px;height:20px;background:var(--line);margin:0 8px"></span>'
 '<span role="group" aria-label="Workspaces" style="display:flex;gap:4px"><sc-for list="{{ spaces }}" as="w"><button onClick="{{ w.pick }}" aria-label="Workspace {{ w.n }}" style="width:24px;height:18px;border-radius:4px;border:1px solid {{ w.edge }};background:{{ w.bg }};color:{{ w.fg }};font-size:11px;text-align:center">{{ w.n }}</button></sc-for></span></div>'
 '<button class="pin" onClick="{{ toggleCC }}" style="width:auto;padding:0 10px;gap:8px;background:{{ ccBg }}" aria-label="Control Center">' + ic('sliders') + '<span style="font-size:13px">{{ mode }}</span></button>'
 + pin('wifi','Network') + pin('vol','Sound') + pin('shield','Security') +
 '<button class="pin" onClick="{{ toggleCal }}" aria-label="Calendar" style="width:auto;text-align:right;font-size:12px;line-height:1.25;padding:0 8px;background:{{ calBg }}"><span><span style="display:block;font-weight:700">12:50</span><span class="muted">Tue 29 Dec</span></span></button>'
 '<button onClick="{{ showDesktop }}" aria-label="Show desktop" title="Show desktop" style="width:8px;align-self:stretch;border-left:1px solid var(--line);margin-right:-8px"></button></nav>')

PANEL_CSS = """
.pin{display:flex;align-items:center;justify-content:center;width:36px;height:calc(100% - 8px);border-radius:var(--rc);flex:none}
.pin:hover{background:var(--raise)}
.task{display:flex;align-items:center;gap:8px;padding:0 14px;align-self:stretch;border-bottom:2px solid var(--accent);background:rgba(255,255,255,.07)}
.task:hover{background:rgba(255,255,255,.14)}
.fav{width:36px;height:36px;border-radius:var(--rc);display:flex;align-items:center;justify-content:center;flex:none}
.fav:hover{background:var(--raise)}
"""

desk = ('<div class="ui" style="position:relative;width:1440px;height:900px;overflow:hidden;background:{{ wall }};--bg:{{ bg }};--surf:{{ surf }};--raise:{{ raise }};--line:{{ line }};--text:{{ text }};--muted:{{ muted }};--accent:{{ accent }};--r:{{ r }};--rc:{{ rc }}">'
 '<div style="position:absolute;left:0;right:0;top:250px;display:flex;justify-content:center;opacity:.14">' + logo(320, '#8D95A8') + '</div>'
 '<sc-if value="{{ showIcons }}"><div style="position:absolute;left:22px;top:22px;display:flex;flex-direction:column;gap:18px;align-items:center;color:#E6E8EC">'
 f'<div style="display:flex;flex-direction:column;align-items:center;gap:4px">{folder()}<span>Home</span></div><div style="display:flex;flex-direction:column;align-items:center;gap:4px">{ic("disk",46)}<span>Computer</span></div></div></sc-if>'
 + FILES + CUSTOM + MENU + CAL +
 '<sc-if value="{{ ccOpen }}"><div style="position:absolute;right:8px;top:{{ popTop }};bottom:{{ popBottom }}">' + CC + '</div></sc-if>'
 + PANEL + '</div>')

DESK_JS = """class Component extends DCLogic {
state={menu:true,cal:false,q:'',min:false,cmin:false,max:false,cc:false,files:true,custom:false,cat:'all',space:1,mode:'Balanced',Style:'Slate',Accent:'Cherry',Theme:'Dark',Wallpaper:'Slate',Panel:'Docked',Position:'Bottom',Size:'Medium',Labels:'Show','Menu button':'With text',Icons:'Show'};
renderVals(){
const s=this.state, set=o=>this.setState(o);
const colors={Cherry:'#D2042D',Green:'#257A43',Blue:'#1F6FD0',Violet:'#7C4DBE',Amber:'#A8530F'};
const accent=colors[s.Accent];
const t=s.Theme==='Dark'?{bg:'#1B1E25',surf:'#232730',raise:'#2C313C',line:'#3A404D',text:'#E6E8EC',muted:'#A9B0BF'}:{bg:'#EEF0F4',surf:'#F4F5F7',raise:'#E2E5EC',line:'#CDD2DC',text:'#1B1E25',muted:'#4F5666'};
const styles={Slate:{r:'8px',rc:'4px',a:'FF'},Rounded:{r:'12px',rc:'6px',a:'FF'},Square:{r:'0px',rc:'0px',a:'FF'}};
const st=styles[s.Style];
const walls={Slate:'#2A303C',Night:'#14161B',Wine:'#3A1C27',Pine:'#1C332C'};
const top=s.Position==='Top', float=s.Panel==='Floating', ph={Small:36,Medium:44,Large:54}[s.Size], pop=(ph+(float?20:8))+'px';
const lists={Style:Object.keys(styles),Accent:Object.keys(colors),Theme:['Dark','Light'],Wallpaper:Object.keys(walls),Panel:['Docked','Floating'],Position:['Bottom','Top'],Size:['Small','Medium','Large'],Labels:['Show','Hide'],'Menu button':['With text','Icon only'],Icons:['Show','Hide']};
const settings=Object.keys(lists).map(name=>({name,opts:lists[name].map(label=>({label,bg:s[name]===label?t.raise:'transparent',fg:'inherit',pick:()=>set({[name]:label})}))}));
const cats=[['all','All applications'],['fav','Favorites'],['ai','Local AI'],['game','Gaming'],['sec','Security'],['priv','Privacy'],['acc','Accessories'],['net','Internet'],['sys','Administration']].map(([id,label])=>({label,bg:s.cat===id?t.raise:'transparent',fg:'inherit',pick:()=>set({cat:id})}));
const show={none:true};const q=s.q.trim().toLowerCase();
[['Files','acc'],['Web Browser','net'],['Terminal','sys'],['Software Manager','sys'],['Cherry Settings','sys'],['Customize','fav'],['Cherry AI','ai'],['Game Hub','game'],['Security Center','sec'],['Privacy','priv']].forEach(([n,c])=>{const on=q?n.toLowerCase().includes(q):(s.cat==='all'||s.cat===c);show['app_'+n.replace(/[^A-Za-z]/g,'')]=on;if(on)show.none=false;});
const spaces=[1,2,3,4].map(n=>({n,bg:s.space===n?accent:'transparent',fg:s.space===n?'#F4F5F7':t.muted,edge:s.space===n?accent:t.line,pick:()=>set({space:n,menu:false,cc:false})}));
const here=s.space===1;
""" + MODES_JS + """
return Object.assign({},t,show,{vol,bright,set_vol,set_bright,accent,r:st.r,rc:st.rc,wall:walls[s.Wallpaper],settings,cats,spaces,modes,modeNote,mode:s.mode,
panelBg:t.bg+st.a,panelTop:top?'0px':'auto',panelBottom:top?'auto':'0px',ph:ph+'px',gap:float?'8px':'0px',panelR:float?st.r:'0px',popTop:top?pop:'auto',popBottom:top?'auto':pop,
menuText:s['Menu button']==='With text',menuBg:s.menu?t.raise:'transparent',ccBg:s.cc?t.raise:'transparent',labelsOn:s.Labels==='Show',showIcons:s.Icons==='Show',
menuOpen:s.menu,ccOpen:s.cc,filesTask:s.files&&here,filesOpen:s.files&&here&&!s.min,customTask:s.custom&&here,customOpen:s.custom&&here&&!s.cmin,
fx:s.max?'8px':'610px',fy:s.max?(top?pop:'8px'):'110px',fw:s.max?'1424px':'700px',fh:s.max?(892-ph-(float?20:8))+'px':'440px',
q:s.q,search:e=>set({q:e.target.value,cat:'all'}),calOpen:s.cal,calBg:s.cal?t.raise:'transparent',toggleCal:()=>set({cal:!s.cal,menu:false,cc:false}),closeMenu:()=>set({menu:false}),maxFiles:()=>set({max:!s.max}),
toggleMenu:()=>set({menu:!s.menu,cc:false,cal:false,q:''}),toggleCC:()=>set({cc:!s.cc,menu:false,cal:false}),
openFiles:()=>set({files:true,min:false,menu:false,space:1}),closeFiles:()=>set({files:false,max:false}),toggleFiles:()=>set({min:!s.min,menu:false,cc:false,cal:false}),
openCustom:()=>set({custom:true,cmin:false,menu:false,space:1}),closeCustom:()=>set({custom:false}),toggleCustom:()=>set({cmin:!s.cmin,menu:false,cc:false,cal:false}),
showDesktop:()=>set({min:true,cmin:true,menu:false,cc:false,cal:false})});
}
}"""
page('Desktop.dc.html', 'Cherry desktop', desk, 1440, 900, DESK_JS, PANEL_CSS)

page('ControlCenter.dc.html', 'Control Center', '<div class="ui" style="width:360px;height:600px;background:#14161B;padding:10px;--accent:#D2042D">' + CC + '</div>', 360, 600,
 "class Component extends DCLogic { state={mode:'Balanced'}; renderVals(){ const accent='#D2042D';\n" + MODES_JS + "\nreturn {modes,modeNote,vol,bright,set_vol,set_bright}; } }")

# ---------- Cherry Settings
def head(title, sub, ctl=''):
    return f'<div style="display:flex;align-items:flex-end;gap:16px"><div style="flex:1"><h1>{title}</h1><div class="muted">{sub}</div></div>{ctl}</div>'
def sec(t): return f'<h3 style="margin-top:4px">{t}</h3>'
def cfg(t='Open'): return f'<button class="btn">{t}</button>'
def stat(*cells): return group(*[row(k, ctl=f'<span class="muted">{v}</span>') for k,v in cells])

PAGES = {
 'ai': head('Local AI','Models run on this PC and listen on 127.0.0.1 only.') + stat(('Graphics','[GPU]'),('Video memory','[VRAM]'),('Runtime','Stopped'))
   + sec('Model library') + group(row('Small chat model','[SIZE] download · runs on most PCs',cfg('Get')), row('Coding model','[SIZE] download · needs more memory',cfg('Get')))
   + sec('Behavior') + group(row('Ask Cherry','Chat window and cherry-ask in the terminal',sw('Ask Cherry')), row('Pause AI during games','Frees graphics memory',sw('Pause AI during games')), row('Ask before reading a file','Permission is per file',sw('Ask before reading a file'))),
 'game': head('Gaming','Game mode quiets background tasks and restores them on exit.', sw('Game mode'))
   + sec('Launchers') + group(row('Steam and Proton','Plays many Windows games',cfg()), row('GPU driver','Guided install with rollback',cfg('Check')), row('Controllers','Setup and testing',cfg()))
   + sec('While playing') + group(row('Performance overlay','FPS, temperature and memory',sw('Performance overlay',False)), row('Silence notifications','Until you quit the game',sw('Silence notifications')), row('Start and exit hooks','Run your own scripts',cfg('Edit'))),
 'sec': head('Security','Protections that are on by default.', cfg('Scan now')) + stat(('Firewall','On'),('Updates','3 ready'),('Last snapshot','Yesterday'))
   + sec('Protection') + group(row('Firewall','Blocks incoming connections',sw('Firewall')), row('Quarantine downloads','Moves files that match known threats',sw('Quarantine downloads')), row('First-launch warning','Asks before unverified apps run',sw('First-launch warning')))
   + sec('Recovery') + group(row('Snapshot before updates','Roll back a bad change',sw('Snapshot before updates')), row('Disk encryption','Chosen during install',cfg('Details'))),
 'priv': head('Privacy','Cherry sends no telemetry.') + sec('Network') + group(row('Ad and tracker blocking','Pause any time',sw('Ad and tracker blocking')), row('Location access','Off unless you allow it',sw('Location access',False)))
   + sec('App permissions') + group(row('Web Browser','Network, Downloads',cfg('Change')), row('Game Hub','Network, Games, controllers',cfg('Change')), row('Software Manager','Network, installs apps',cfg('Change')))
   + sec('Your data') + group(row('Recent files history','Off keeps no list',sw('Recent files history',False)), row('Encrypted vault','Notes and email aliases',cfg())),
}
# Settings: cinnamon-settings layout (icon grid by category, page with back button)
GRID=[('Cherry',[('ai','Local AI','chip'),('game','Gaming','pad'),('sec','Security','shield'),('priv','Privacy','eye')]),
 ('Appearance',[('','Backgrounds','eye'),('','Effects','sliders'),('','Fonts','term'),('','Themes','sliders')]),
 ('Preferences',[('','Applets','bag'),('','Date & Time','gear'),('','Notifications','warn'),('','Panel','sliders'),('','Windows','folder'),('','Workspaces','disk')]),
 ('Hardware',[('','Display','gear'),('','Keyboard','term'),('','Network','wifi'),('','Power','power'),('','Sound','vol')]),
 ('Administration',[('','Drivers','chip'),('','Firewall','shield'),('','Users','lock')])]
def cell(k,n,i): return f'<button class="cell" onClick="{{{{ {"go_"+k if k else "none"} }}}}"><span style="color:var(--{"accent" if k else "muted"})">{ic(i,32)}</span><span>{n}</span></button>'
grid=''.join(f'<h3 style="padding:12px 0 4px;border-bottom:1px solid var(--line)">{g}</h3><div style="display:flex;flex-wrap:wrap;padding:8px 0">'+''.join(cell(*x) for x in items)+'</div>' for g,items in GRID)
hubs=('<div class="ui win" style="width:1000px;height:640px"><div class="bar"><span style="width:96px"><sc-if value="{{ inPage }}"><button class="btn" aria-label="Back" onClick="{{ back }}">'+ic('back',16)+'</button></sc-if></span><b>System Settings</b>'+WIN_BTNS+close()+'</div>'
 '<main style="flex:1;overflow:auto;padding:8px 32px 24px"><sc-if value="{{ home }}"><div class="enter">'+grid+'</div></sc-if>'
 + ''.join(f'<sc-if value="{{{{ is_{k} }}}}"><div class="enter" style="display:flex;flex-direction:column;gap:12px;max-width:640px;margin:0 auto;padding-top:16px">{v}</div></sc-if>' for k,v in PAGES.items())+'</main></div>')
page('Hubs.dc.html','System Settings',hubs,1000,640,
 "class Component extends DCLogic { state={tab:''}; renderVals(){ const t=this.state.tab,o={home:!t,inPage:!!t,back:()=>this.setState({tab:''}),none:()=>{}}; ['ai','game','sec','priv'].forEach(k=>{o['is_'+k]=t===k;o['go_'+k]=()=>this.setState({tab:k});}); return o; } }",
 '.cell{width:128px;display:flex;flex-direction:column;align-items:center;gap:6px;padding:10px 4px;border-radius:var(--rc);text-align:center}.cell:hover{background:var(--raise)}')

# Software: mintinstall layout
CATS=[('Accessories','folder'),('Games','pad'),('Graphics','eye'),('Internet','globe'),('Local AI','chip'),('Office','disk'),('Programming','term'),('Sound & Video','vol')]
APPS=[('Steam','Game store and launcher','pad'),('GIMP','Image editor','eye'),('VLC','Media player','vol'),('LibreOffice','Documents and spreadsheets','disk'),('Ollama','Run AI models on this PC','chip'),('Firefox','Web browser','globe')]
sw_body=('<div class="ui win" style="width:900px;height:620px"><div class="bar"><span style="width:96px"></span><b>Software Manager</b>'+WIN_BTNS+close()+'</div>'
 '<label style="display:flex;gap:8px;align-items:center;margin:12px auto 0;width:360px;border:1px solid var(--line);border-radius:var(--rc);padding:6px 10px;background:var(--bg)">'+ic('search',15)+'<input aria-label="Search" placeholder="Search" value="{{ q }}" onChange="{{ search }}" style="background:none;border:0;outline:0;color:inherit;font:inherit;flex:1"></label>'
 '<main style="flex:1;overflow:auto;padding:12px 24px"><h3 style="padding:8px 0">Categories</h3><div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px">'
 +''.join(f'<button class="btn" style="display:flex;align-items:center;gap:10px;padding:8px 12px">{ic(i)}<span>{n}</span></button>' for n,i in CATS)+
 '</div><h3 style="padding:20px 0 8px">Top Rated</h3><div style="display:grid;grid-template-columns:1fr 1fr;column-gap:24px"><sc-for list="{{ apps }}" as="a"><div class="row" style="border-bottom:1px solid var(--line)"><span style="flex:1"><span style="display:block;font-weight:500">{{ a.n }}</span><span class="muted" style="font-size:13px">{{ a.d }}</span></span><button class="btn" onClick="{{ a.go }}">{{ a.label }}</button></div></sc-for></div></main></div>')
page('Software.dc.html','Software Manager',sw_body,900,620,
 "class Component extends DCLogic { state={q:'',got:[]}; renderVals(){ const s=this.state, A="+json.dumps([[n,d] for n,d,i in APPS])+"; return {q:s.q,search:e=>this.setState({q:e.target.value}),apps:A.filter(a=>a[0].toLowerCase().includes(s.q.toLowerCase())).map(([n,d])=>({n,d,label:s.got.includes(n)?'Remove':'Install',go:()=>this.setState({got:s.got.includes(n)?s.got.filter(x=>x!==n):s.got.concat(n)})}))}; } }")

# Updates: mintupdate layout
up_body=('<div class="ui win" style="width:900px;height:560px"><div class="bar"><span style="width:96px"></span><b>Update Manager</b>'+WIN_BTNS+close()+'</div>'
 '<div style="display:flex;gap:6px;padding:8px 12px;border-bottom:1px solid var(--line)"><button class="btn" onClick="{{ clear }}">Clear</button><button class="btn" onClick="{{ all }}">Select All</button><button class="btn">Refresh</button><button class="btn go" onClick="{{ install }}">Install Updates</button></div>'
 '<div style="display:flex;gap:12px;padding:6px 16px;background:var(--bg);font-weight:500"><span style="width:20px"></span><span style="width:96px">Type</span><span style="flex:1">Name</span><span style="width:120px">New Version</span></div>'
 '<main style="flex:1;overflow:auto"><sc-for list="{{ rows }}" as="r"><label style="display:flex;gap:12px;padding:8px 16px;border-bottom:1px solid var(--line);align-items:center"><input type="checkbox" checked="{{ r.on }}" onChange="{{ r.flip }}" style="width:20px;accent-color:var(--accent)"><span style="width:96px" class="muted">{{ r.type }}</span><span style="flex:1">{{ r.name }}</span><span style="width:120px" class="mono">[VERSION]</span></label></sc-for>'
 '<sc-if value="{{ empty }}"><p style="text-align:center;padding:48px">Your system is up to date</p></sc-if></main>'
 '<div class="muted" style="padding:8px 16px;border-top:1px solid var(--line);background:var(--bg)">{{ status }}</div></div>')
page('Updates.dc.html','Update Manager',up_body,900,560,
 "class Component extends DCLogic { state={sel:[0,1,2],done:[]}; renderVals(){ const s=this.state, U=[['Security','Firefox'],['Security','OpenSSL'],['Software','Cinnamon']]; const rows=U.map(([type,name],i)=>({type,name,i,on:s.sel.includes(i),flip:()=>this.setState({sel:s.sel.includes(i)?s.sel.filter(x=>x!==i):s.sel.concat(i)})})).filter(r=>!s.done.includes(r.i)); const n=rows.filter(r=>r.on).length; return {rows,empty:!rows.length,status:n+' updates selected',clear:()=>this.setState({sel:[]}),all:()=>this.setState({sel:[0,1,2]}),install:()=>this.setState({done:s.done.concat(s.sel),sel:[]})}; } }")

# ---------- Welcome: follows Linux Mint's mintwelcome layout (header bar, sidebar, pages, Launch rows)
W_CSS = """
.hb{height:46px;display:flex;align-items:center;padding:0 8px;background:var(--bg);border-bottom:1px solid var(--line);flex:none}
.side{width:176px;flex:none;background:var(--bg);border-right:1px solid var(--line);padding:6px}
.side button{display:block;width:100%;text-align:left;padding:7px 12px;border-radius:var(--rc)}
.side button:hover{background:var(--raise)}
.first{display:flex;gap:18px;padding:0 0 22px}
.first h3{font-size:15px;margin-bottom:2px}
.first p{margin:0 0 8px}
.launch{background:var(--accent);color:#F4F5F7;border-radius:var(--rc);padding:4px 18px;min-height:28px}
.launch:hover{filter:brightness(1.1)}
.sq{width:22px;height:22px;border-radius:3px}
"""
def row(icon, title, text, extra=''):
    return (f'<div class="first"><span style="flex:none;color:var(--muted)">{ic(icon,40)}</span><div style="flex:1;min-width:0"><h3>{title}</h3><p>{text}</p>{extra}'
            f'<div style="text-align:center"><button class="launch" onClick="{{{{ launch }}}}">Launch</button></div></div></div>')
def pg(key, inner): return f'<sc-if value="{{{{ {key} }}}}"><div class="enter" style="padding:24px 32px 8px">{inner}</div></sc-if>'
colors = ('<div style="display:flex;justify-content:center;align-items:center;gap:8px;margin:0 0 8px"><sc-for list="{{ accents }}" as="o"><button class="sq" aria-label="{{ o.title }}" aria-pressed="{{ o.on }}" onClick="{{ o.pick }}" style="background:{{ o.color }};box-shadow:{{ o.shadow }}"></button></sc-for></div>'
          '<label style="display:flex;justify-content:center;align-items:center;gap:10px;margin:0 0 10px">Dark mode<input type="checkbox" class="sw" checked="{{ isDark }}" onChange="{{ flip }}"></label>')
wel = ('<div class="ui win" style="width:800px;height:600px;--bg:{{ bg }};--surf:{{ surf }};--raise:{{ raise }};--line:{{ line }};--text:{{ text }};--muted:{{ muted }};--accent:{{ accent }}">'
 '<div class="hb"><span style="width:96px"></span><b style="flex:1;text-align:center">Welcome</b><span style="width:96px;display:flex;justify-content:flex-end;gap:6px">' + WIN_BTNS + close() + '</span></div>'
 '<div style="display:flex;flex:1;min-height:0"><nav class="side"><sc-for list="{{ nav }}" as="n"><button onClick="{{ n.go }}" style="background:{{ n.bg }}">{{ n.label }}</button></sc-for></nav>'
 '<main style="flex:1;min-width:0;overflow:auto">'
 + pg('home', '<div style="text-align:center;padding-top:56px">' + logo(112) + '<h1 style="font-size:28px;font-weight:300;margin-top:20px">Welcome to Cherry</h1><p class="muted" style="margin:4px 0 28px">Version 0.1, based on Debian 13</p><button class="launch" onClick="{{ start }}">Let’s go</button></div>')
 + pg('steps',
   row('sliders','Desktop Colors','Pick a color, and a light or dark desktop.', colors)
   + row('undo','System Snapshots','Set up snapshots now. If an update breaks something, you can roll back.')
   + row('chip','Driver Manager','Most hardware works already. Check here for graphics or Wi-Fi drivers.')
   + row('warn','Update Manager','The shield in the panel tells you when updates are ready.')
   + row('gear','System Settings','Set up your screens, mouse, keyboard and panel.')
   + row('bag','Software Manager','Get a browser, games, local AI tools and anything else.')
   + row('shield','Firewall','Check that the firewall is on.'))
 + pg('docs', row('disk','User Guide','How to install, update and recover Cherry.') + row('eye','New Features','What changed in this version.') + row('warn','Release Notes','Known problems and how to work around them.'))
 + pg('help', row('search','Cherry Doctor','Checks your system and writes a report you can read before sharing.') + row('globe','Forums','Ask other people who use Cherry.'))
 + pg('give', row('term','Contribute','Report a bug, translate, or send a patch.'))
 + '<div class="muted" role="status" style="padding:0 32px 12px;text-align:center">{{ opened }}</div></main></div>'
 '<div style="display:flex;justify-content:flex-end;padding:8px 14px;background:var(--bg);border-top:1px solid var(--line)"><label style="display:flex;align-items:center;gap:8px"><input type="checkbox" checked="{{ startup }}" onChange="{{ toggleStartup }}" style="accent-color:var(--accent)">Show this dialog at startup</label></div></div>')
W_JS = """class Component extends DCLogic {
state={page:'home',dark:true,accent:'Cherry',startup:true,opened:''};
renderVals(){
const s=this.state,set=o=>this.setState(o);
const colors={Cherry:'#D2042D',Green:'#257A43',Blue:'#1F6FD0',Violet:'#7C4DBE',Amber:'#A8530F'};
const t=s.dark?{bg:'#1B1E25',surf:'#232730',raise:'#2C313C',line:'#3A404D',text:'#E6E8EC',muted:'#A9B0BF'}:{bg:'#E9EBF0',surf:'#F7F8FA',raise:'#DDE1E9',line:'#CDD2DC',text:'#1B1E25',muted:'#4F5666'};
const nav=[['home','Welcome'],['steps','First Steps'],['docs','Documentation'],['help','Help'],['give','Contribute']].map(([k,label])=>({label,bg:s.page===k?t.raise:'transparent',go:()=>set({page:k,opened:''})}));
const o={};['home','steps','docs','help','give'].forEach(k=>o[k]=s.page===k);
return Object.assign(o,t,{nav,accent:colors[s.accent],isDark:s.dark,startup:s.startup,opened:s.opened,
accents:Object.keys(colors).map(n=>({title:n,color:colors[n],on:s.accent===n,shadow:s.accent===n?'0 0 0 2px '+t.text:'none',pick:()=>set({accent:n})})),
start:()=>set({page:'steps'}),flip:()=>set({dark:!s.dark}),toggleStartup:()=>set({startup:!s.startup}),
launch:()=>set({opened:'Opens in the real system.'})});
}
}"""
page('Welcome.dc.html','Welcome',wel,800,600,W_JS,W_CSS)

# ---------- dialogs
def dialog(app_, icon, title, text, detail, a, b):
    return (f'<div class="win" style="width:420px;height:300px"><div class="bar"><b>{app_}</b>{close()}</div>'
            f'<div style="flex:1;padding:22px 22px 0;display:flex;gap:16px"><span style="color:#FF7A8C">{ic(icon,30)}</span><div style="min-width:0"><h2>{title}</h2><p class="muted" style="margin:8px 0 12px">{text}</p>'
            f'<div class="mono" style="background:var(--bg);border:1px solid var(--line);border-radius:var(--rc);padding:7px 10px;overflow-wrap:anywhere">{detail}</div></div></div>'
            f'<div style="display:flex;justify-content:flex-end;gap:8px;padding:14px 18px"><button class="btn">{a}</button><button class="btn go">{b}</button></div></div>')
page('Prompts.dc.html','Safety dialogs','<div class="ui" style="width:1440px;height:360px;background:#14161B;display:flex;justify-content:center;align-items:center;gap:40px">'
 + dialog('Download Scan','shield','A file was quarantined','It matched a known threat and was moved aside. Nothing was deleted.','~/Downloads/setup-tool.run','Delete permanently','Keep quarantined')
 + dialog('Unverified App','warn','This app hasn’t been checked','It came from the internet and can read and change your files.','PhotoSorter.AppImage','Open anyway','Don’t open')
 + dialog('Update Manager','undo','Undo the last update?','Restores the system snapshot and restarts. Your documents stay as they are.','snapshot: before last update','Cancel','Restore and restart')
 + '</div>', 1440, 360)

# ---------- brief: contents column + document
def sect(i, t, inner): return f'<section id="s{i}" style="padding:0 0 40px"><h2 style="padding-bottom:8px;border-bottom:1px solid var(--line)">{t}</h2>{inner}</section>'
def dl(rows): return ''.join(f'<div style="display:flex;gap:20px;padding:9px 0;border-bottom:1px solid var(--line)"><b style="width:170px;flex:none;font-weight:500">{k}</b><span class="muted" style="flex:1">{v}</span></div>' for k,v in rows)
S = [
 ('Direction', dl([('Layout','One bottom panel. Menu and pinned apps left; open windows and workspaces center; Control Center, tray and clock right.'),('Feel','Flat slate surfaces. Cherry only for switches, primary buttons and key indicators. Rows and dividers instead of cards. Spacing in steps of 4px. No gradients, blur or random sounds.'),('Logo','A hexagonal C. Two other options are on the Logo board.')])),
 ('What comes from where', dl([('linuxmint/mint-l-theme','Panel height near 40px, window list, workspace switcher.'),('Colloid-gtk-theme (GPL-3.0)','Roomy menu rows and the 2px line under open windows. Cherry uses smaller corners: 4px and 8px.'),('Catppuccin-GTK (GPL-3.0)','Nothing taken yet; its Cinnamon CSS was not reviewed. The colors are Cherry’s own.'),('kingolo (MIT)','Ctrl K search, style presets (Slate, Rounded, Square corners), docked or floating panel.'),('Before shipping','Keep license notices and share changes where a theme’s code is reused. Confirm the Mint-L license. No other project’s names or artwork.')])),
 ('Features', '<p class="muted" style="margin:8px 0 0">Target list. Plugins, presets and mod packs come after 1.0.</p>' + dl([('Desktop','Panel, menu, window list, tray · workspaces and snapping · file manager · Software and Update Manager · Settings and Welcome · screenshots, clipboard history · Night Light, Do Not Disturb'),('Local AI','Ollama or llama.cpp on 127.0.0.1 · GPU and VRAM check, CPU fallback · model library with sizes · chat window and cherry-ask · per-file read permission · AI mode'),('Gaming','Gaming mode with restore on exit · Steam, Proton, GameMode · MangoHud overlay · controllers · guided GPU drivers · start and exit hooks'),('Security','Firewall on by default · download scan and quarantine · unverified-app warning · disk encryption option · Secure Boot · updates with rollback'),('Privacy','No Cherry telemetry · ad and tracker blocking · app permissions · encrypted notes vault · email aliases · local-only AI'),('Essentials','Install beside Windows · backups and restore · recovery mode · Wi-Fi, Bluetooth, printing · accessibility and languages · cherry doctor')])),
 ('Customization', dl([('Style','Preset, accent, light or dark, wallpaper, icons, cursor, fonts, window buttons, corners.'),('Panel','Docked or floating, top or bottom, size, labels, applets and order.'),('Menu','Button, size, favorites, categories, shortcut.'),('Behavior','Shortcuts, hot corners, workspaces, animations, sounds, notifications.'),('Safety net','Export a preset, import with a preview, reset any page.')])),
 ('Color and type', '<div style="display:flex;gap:8px;margin:14px 0">' + ''.join(f'<div style="flex:1"><div style="height:56px;border-radius:var(--rc);border:1px solid var(--line);background:{c}"></div><div style="font-size:13px;margin-top:4px">{n}</div><div class="mono muted" style="font-size:12px">{c}</div></div>' for n,c in [('Base','#1B1E25'),('Window','#232730'),('Raised','#2C313C'),('Line','#3A404D'),('Text','#E6E8EC'),('Cherry','#D2042D')]) + '</div>' + dl([('Headings','Ubuntu, bold, larger size'),('Interface','Ubuntu, regular. Muted gray for secondary text.'),('Code','<span class="mono">Ubuntu Mono · cherry doctor --verbose</span>'),('Access','4.5:1 text contrast, visible focus, reduced motion respected.')])),
 ('Right now', dl([('1. Set up Debian','Debian 13 with Cinnamon in a VM.'),('2. Make the theme','Fork one base theme, rename to Cherry, apply the colors and corners.'),('3. Panel and menu','Cinnamon settings and the Cherry menu icon.'),('4. Save the defaults','Export the settings into config/.'),('5. First hub','Local AI against a mock server.')])),
]
brief = ('<div class="ui" style="width:1280px;min-height:2080px;background:var(--surf)"><div style="display:flex">'
 '<aside style="width:280px;flex:none;padding:36px 24px;background:var(--bg);border-right:1px solid var(--line);align-self:stretch;min-height:2080px">' + logo(40) + '<h1 style="margin-top:14px">Cherry OS</h1><div class="muted" style="margin-bottom:26px">Design brief, version 5</div>'
 + ''.join(f'<a href="#s{i}" class="item" style="color:inherit;text-decoration:none">{t}</a>' for i,(t,_) in enumerate(S)) + '</aside>'
 '<main style="flex:1;padding:40px 56px;max-width:920px"><p class="d" style="font-size:22px;line-height:1.4;margin:0 0 36px;font-weight:500">A Debian 13 and Cinnamon desktop for local AI, gaming, security and privacy. Every part of it can be changed.</p>'
 + ''.join(sect(i,t,x) for i,(t,x) in enumerate(S)) + '</main></div></div>')
page('Main.dc.html','Cherry OS design brief',brief,1280,2080)

# ---------- logo board: new type and slate surfaces
s = open(f'{R}/Logo.dc.html').read()
s = re.sub(r'href="https://fonts.googleapis.com/css2[^"]*"', f'href="{FONTS}"', s)
s = re.sub(r"'?Red Hat (Text|Display)'?(?=,)", "'Ubuntu'", s)
for a,b in [('#222226','#1B1E25'),('#2E2E33','#232730'),('#38383E','#2C313C'),('#44444C','#3A404D'),('#DADADA','#E6E8EC')]: s = s.replace(a,b)
open(f'{R}/Logo.dc.html','w').write(s)

c = json.load(open(f'{R}/canvas.json'))
c['boards']['Main.dc.html']['h'] = 2080
c['boards']['Desktop.dc.html']['title'] = 'Desktop: menu, Control Center, workspaces'
def fit(o):
    if isinstance(o,dict):
        if 'Welcome.dc.html' in o and isinstance(o['Welcome.dc.html'],dict): o['Welcome.dc.html'].update(w=800,h=600)
        for v in o.values(): fit(v)
fit(c)
Y=max(v['y']+v['h'] for k,v in c['boards'].items() if k not in ('Software.dc.html','Updates.dc.html'))+120
for k,x,w,h,t in [('Software.dc.html',0,900,620,'Software Manager'),('Updates.dc.html',980,900,560,'Update Manager')]:
    c['boards'][k]={'x':x,'y':Y,'w':w,'h':h,'title':t,'is_interactive':True}
    if 'order' in c and k not in c['order']: c['order'].append(k)
c['boards']['Hubs.dc.html']['title']='System Settings'
json.dump(c, open(f'{R}/canvas.json','w'))
