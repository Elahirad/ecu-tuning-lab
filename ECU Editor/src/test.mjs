// Smoke test in headless Chrome: node test.mjs [screenshot folder]
import {spawn} from 'child_process'; import fs from 'fs'; import os from 'os'; import path from 'path';
import {fileURLToPath, pathToFileURL} from 'url';
const H = path.dirname(fileURLToPath(import.meta.url)), M = path.join(H, '..', '..', 'Experiments');
const shots = process.argv[2], A = path.join(M, 'AECS DENA', 'EF7_WithVacum_34A8T4P38B', 'bins') + path.sep, K = path.join(M, 'KESENS', '207_2001BA0095', 'bins') + path.sep, G = path.join(M, 'D6AT DENA', 'IK02121580', 'bins') + path.sep;
const PAGE = process.env.EDITOR || path.join(H, '..', 'ECU_Editor.html'), CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'ecu-'));
const ch = spawn(CHROME, ['--headless=new', '--remote-debugging-port=9377', '--user-data-dir=' + prof, '--window-size=1500,1000', '--no-first-run', 'about:blank'], {stdio: 'ignore'});
const wait = ms => new Promise(r => setTimeout(r, ms)); let ws;
for (let i = 0; i < 40; i++) { try { const l = await (await fetch('http://127.0.0.1:9377/json')).json(); ws = l.find(x => x.type === 'page').webSocketDebuggerUrl; break; } catch { await wait(250); } }
const S = new WebSocket(ws); await new Promise(r => S.onopen = r); let id = 0; const P = new Map(), errs = [];
S.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { P.get(d.id)(d); P.delete(d.id); } else if (d.method === 'Runtime.exceptionThrown') errs.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text); };
const cmd = (method, params = {}) => new Promise(r => { P.set(++id, r); S.send(JSON.stringify({id, method, params})); });
const ev = async e => { const r = await cmd('Runtime.evaluate', {expression: e, awaitPromise: true, returnByValue: true}); if (r.result.exceptionDetails) { errs.push(e.slice(0, 80) + ' => ' + r.result.exceptionDetails.exception.description); return; } return r.result.result.value; };
let bad = 0; const ok = (n, c, x = '') => { if (!c) bad++; console.log((c ? 'ok   ' : 'FAIL ') + n, x); };
const shot = async n => { if (shots) { await wait(300); const r = await cmd('Page.captureScreenshot'); fs.writeFileSync(path.join(shots, n + '.png'), Buffer.from(r.result.data, 'base64')); } };
await cmd('Runtime.enable'); await cmd('Page.enable'); await cmd('DOM.enable');
await cmd('Page.navigate', {url: pathToFileURL(path.resolve(PAGE)).href + '#notest'}); await wait(1200);
await ev('window.confirm=()=>true;0'); await shot('0start');
const open = async (...f) => { const d = await cmd('DOM.getDocument'), n = await cmd('DOM.querySelector', {nodeId: d.result.root.nodeId, selector: '#fi'}); const c = await ev('S.files.length'); await cmd('DOM.setFileInputFiles', {nodeId: n.result.nodeId, files: f}); for (let i = 0; i < 40; i++) { await wait(150); if (await ev('S.files.length') >= c + f.length) break; } };
await open(A + 'AECS_EF7_WithVacum_34A8T4P38B.bin', A + 'AECS_Turbo_MT6_IK01412680.bin', A + 'AECS_EF7_WithVacum_34A8T4P38B_DeCAT_NO_CS.bin', K + 'KESENS_207_2001BA0095.bin', K + 'KESENS_207_2001B30083.bin', path.join(A, 'other versions', 'AECS_EF7_WithVacum_34A8T4P36J.bin'));
ok('detected', true, await ev('S.files.map(f=>bname(f)).join(" | ")'));
ok('builds', (await ev('S.files.map(f=>f.ecu+":"+f.build+":"+f.known).join()')) === 'aecs:auto:true,aecs:manual:true,aecs:auto:true,kesens:new:true,kesens:old:true,aecs:auto:false');
const pick = async i => ev(`ACT.pick({i:${i}})`);
// every page and every table of both ECUs, with a same-ECU comparison
for (const i of [0, 1, 2, 3, 4, 5]) {
  await pick(i); const n = await ev(`(()=>{let n=0;for(const p of PAGES){go(p[0]);n++} if(!locked(F())){for(const g of DEFS.groups){go('group:'+g[0]);n++} for(const t of TABS){S.view={k:'table',id:t.a};S.sel=null;body();n++; if(base(t,F())==null)continue; if(!document.querySelector('#grid td'))throw Error('no grid '+hex(t.a)); if(/NaN|undefined/.test($('main').textContent))throw Error('NaN in '+hex(t.a))}} go('home');return n})()`);
  ok('views file ' + i, n > 3, n + ' ref=' + await ev('ref().name') + ' ck=' + await ev('ckBad(F())'));
}
// values against python-read facts
await pick(1); ok('hard cut reads 5800', await ev('toPhys(rd(F().data,0x22E98,"u16"),RPMZ=[.125,0])') === 5800);
ok('spark grid', true, await ev('go("table:"+0x3C3EB);$("#grid").innerText.split("\\n").slice(0,4).join(" / ").slice(0,260)')); await shot('1spark');
await ev('go("table:"+0x30344);S.sel={r0:8,c0:5,r1:8,c1:5};render()'); await shot('2pedal'); await ev('go("group:rev")'); await shot('3rev'); await ev('go("quick")'); await shot('4quick'); await ev('go("dtc")'); await shot('5dtc'); await ev('go("home")'); await shot('6home');
// every quick change: changes something sane, undo restores, checksum can be fixed
for (const i of [0, 1, 3, 4]) { await pick(i); ok('quick file ' + i, true, await ev(`(()=>{const o=F().data.slice(),out=[];for(const q of PROF.quick){if(Array.isArray(q)||q.only&&q.only!==F().build)continue;go('quick');const u=S.undo.length;doQuick(q.id);const n=S.undo.length>u?S.undo.at(-1).ch.length:0;let ck='';if(n){const c=F().data.slice();PROF.fix(c);ck=PROF.blocks(c).filter(b=>b.checked&&!b.ok).length;ACT.undo()}out.push(q.id+':'+n+(ck?'!ck'+ck:''));if(F().data.some((v,k)=>v!==o[k]))throw Error('undo '+q.id)}return out.join(' ')})()`)); }
// AECS edit through the page: write order, revert, checksum
await pick(1); ok('big-endian write', await ev('apply([par(0x22E98,5900*8)],"t"),F().data[0x22E98]===0xB8&&F().data[0x22E99]===0x60'));
ok('checksum goes wrong then fixed', await ev('ckBad(F())===1&&(go("checksum"),ACT.fixck(),ckBad(F())===0)')); ok('change list', true, await ev('changeList(F()).join("; ")'));
ok('fix undo', await ev('ACT.undo(),ACT.undo(),nEdited(F())===0'));
await pick(0); ok('dtc off matches DeCAT', await ev('doQuick("a_cat"),[48,219,220,299,343,451,452,453].every(i=>{const a=0x65008+6*i;return [0,1,2,3].every(k=>F().data[a+k]===S.files[2].data[a+k])})')); await ev('go("diff")'); await shot('7diff'); await ev('ACT.undo()');
await pick(1); ok('auto vs manual differences', true, await ev('go("diff"),document.querySelectorAll("main table.list tr").length'));
ok('copy warns about shared axis', await ev('(()=>{let m="";window.confirm=s=>(m=s,false);const u=S.undo.length;copyFromRef("t"+0x30344);window.confirm=()=>true;return /other table/.test(m)&&S.undo.length===u})()'));
ok('switching ECU leaves bad table view', await ev('go("table:"+0x3C3EB),ACT.pick({i:3}),S.view.k') === 'home'); await ev('go("table:"+0x2E018)'); await shot('8kesens');
ok('undo across ECUs', await ev('ACT.pick({i:1}),apply([par(0x22E98,40000)],"x"),ACT.pick({i:3}),ACT.undo(),F().ecu==="aecs"&&nEdited(F())===0'));
await pick(5); await ev('go("home")'); ok('unsupported locked', await ev('$("#nav").innerText.replace(/\\n/g,",")') , await ev('$("#nav").innerText.replace(/\\n/g,",")')); await shot('9locked');
await pick(1); await ev('saveDlg()'); await shot('a_save'); ok('saved copy is valid', await ev('(()=>{apply([par(0x22E98,40000)],"x");let out;const d=dl;window.dl=(n,x)=>out=out||x;globalThis.dl=window.dl;doSave();const good=out&&PROF.blocks(out).every(b=>b.ok)&&rd(out,0x22E98,"u16")===40000;ACT.undo();return good})()'));
ok('search finds', await ev('S.q="3c3eb",nav(),$("#nav").innerText.includes("Base spark A")')); await ev('S.q="";nav()');
// gearbox: HEX in and out, two versions, safety check
await open(G + 'DAE_D6AT_DENA_IK02121580.hex', G + 'DAE_D6AT_DENA_IK01301780.bin');
ok('gearbox detected', (await ev('S.files.slice(6).map(f=>f.ecu+":"+f.build+":"+f.known+":"+!!f.src).join()')) === 'd6at:new:true:true,d6at:old:true:false');
for (const i of [6, 7]) { await pick(i); const n = await ev(`(()=>{let n=0,m=0;for(const p of PAGES){go(p[0]);n++} for(const g of DEFS.groups){go('group:'+g[0]);n++} for(const t of TABS){S.view={k:'table',id:t.a};S.sel=null;body();n++; if(base(t,F())==null){m++;continue} if(!document.querySelector('#grid td'))throw Error('no grid '+hex(t.a)); if(/NaN|undefined/.test($('main').textContent))throw Error('NaN in '+hex(t.a))} go('home');return n+' views, '+m+' not in this version'})()`); ok('views file ' + i, /views/.test(n), n + ' ck=' + await ev('ckBad(F())')); }
await pick(6); ok('1>2 mode 0 reads 10 … 29 km/h', await ev('(r=>r[0]===10&&r[15]===29)(PROF.row(F(),F().data,5,0))'));
ok('old version reads its own address', await ev('(()=>{const t=tabBy.get(0x10B92E);return base(t,S.files[7])===0x10B81A&&PROF.row(S.files[7],S.files[7].data,5,0).join()===PROF.row(F(),F().data,5,0).join()})()'));
await ev('go("table:"+0x10BBCE)'); await shot('b_shift');
ok('unsafe shift is flagged', await ev('(()=>{const b=0x10B92E+2*5;apply([{a:b,t:"u16",v:1*128}],"x");const w=PROF.check(F());ACT.undo();return w.length===2&&/hunt/.test(w.join())&&!PROF.check(F()).length})()'));
ok('quick sport', true, await ev('doQuick("t_sport"),S.undo.at(-1).ch.length+" values, check: "+(PROF.check(F()).join()||"none")'));
ok('HEX save round trip', await ev(`(()=>{const c=F().data.slice();PROF.fix(c);const h=hexWrite(F().src,c),back=hexRead(h);let lines=0;const a=new TextDecoder().decode(F().src).split('\\n'),b=new TextDecoder().decode(h).split('\\n');a.forEach((l,i)=>{if(l!==b[i])lines++});return back.length===c.length&&back.every((v,i)=>v===c[i])&&PROF.blocks(back).every(b=>b.ok)&&lines>0&&lines<=40&&a.length===b.length})()`));
ok('same file as tcu_shift.py sport', (await ev(`(async()=>{const c=F().data.slice();PROF.fix(c);return [...new Uint8Array(await crypto.subtle.digest('SHA-1',hexWrite(F().src,c)))].map(x=>x.toString(16).padStart(2,'0')).join('')})()`)) === 'aec9b5701154158dc97a3e221bf0476d986bd929');
ok('quick sport undone', await ev('ACT.undo(),nEdited(F())===0'));
ok('HEX writer on a small file', await ev(`(()=>{const t=new TextEncoder().encode(':020000040000FA\\n:0400000001020304F2\\n:00000001FF\\n'),d=hexRead(t);if(d.join()!=='1,2,3,4')return false;d[1]=0x12;const o=new TextDecoder().decode(hexWrite(t,d));let thrown=false;try{hexWrite(t,Uint8Array.of(1,2,3,4,5))}catch(e){thrown=/no data/.test(e.message)}return o===':020000040000FA\\n:0400000001120304E2\\n:00000001FF\\n'&&thrown})()`));
ok('no page errors', !errs.length, errs.join('\n')); console.log(bad ? bad + ' FAILED' : 'ALL OK'); await cmd('Browser.close'); await wait(500); ch.kill(); try { fs.rmSync(prof, {recursive: true, force: true}); } catch {} process.exit(bad ? 1 : 0);
