import {readFileSync,writeFileSync} from 'fs';
const s=ms=>new Promise(r=>setTimeout(r,ms));const p=(await(await fetch('http://127.0.0.1:9390/json')).json()).find(t=>t.type=='page'&&/discord.com/.test(t.url));
const ws=new WebSocket(p.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const m={};ws.onmessage=e=>{const d=JSON.parse(e.data);m[d.id]?.(d)};
const S=(method,params={})=>new Promise(r=>{m[++id]=r;ws.send(JSON.stringify({id,method,params}))});
const ev=async x=>{const d=await S('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true,userGesture:true});if(d.result?.exceptionDetails)console.log('EXC',(d.result.exceptionDetails.exception?.description||'').slice(0,300));return d.result?.result?.value};
const photo=async n=>{const d=await S('Page.captureScreenshot',{format:'png'});writeFileSync(n,Buffer.from(d.result.data,'base64'));console.log(n)};
await S('Emulation.setDeviceMetricsOverride',{width:1600,height:900,deviceScaleFactor:2.4,mobile:false});
await ev(`(()=>{const c=document.getElementById('tournage')??document.createElement('style');c.id='tournage';c.textContent='[data-list-item-id="guildsnav___${'$'}{0}"]{}';document.body.append(c);const autre=Object.values(Vencord.Webpack.Common.GuildStore.getGuilds()).filter(g=>g.name!='Dionysos Glass').map(g=>'div:has(> [data-list-item-id="guildsnav___'+g.id+'"]),[data-list-item-id="guildsnav___'+g.id+'"]{visibility:hidden!important}');c.textContent=autre.join('')})()`);
const i='window.__TAURI__.core.invoke';
const montre=`const css=await ${i}('glass_css');let e=document.getElementById('dionysos-glass-live')??document.createElement('style');e.id='dionysos-glass-live';e.textContent=css;document.body.append(e);`;
for(const [n,nom] of [['nuit','Nuit'],['vin','Vin'],['verger','Verger']]){
 const b=readFileSync(n+'.jpg').toString('base64');
 await ev(`(async()=>{await ${i}('glass_apply',{settings:{shade:.22,tint:.22,blur:18,accent:'picture',wallpaper:'own'},picture:'${b}'});await ${i}('glass_theme_save',{name:'${nom}'});${montre}Vencord.Webpack.Common.NavigationRouter.transitionTo('/channels/${process.argv[2]}/1586136951499792457')})()`);
 await s(2600);await ev(`document.activeElement?.blur()`);await photo(n+'-bienvenue.png');
}
await ev(`Vencord.Webpack.Common.SettingsRouter.openUserSettings('dionysos_glass_panel')`);await s(2500);
for(const [n,nom] of [['verger','Verger'],['vin','Vin'],['nuit','Nuit']]){await ev(`[...document.querySelectorAll('.dg-theme-use')].find(b=>b.innerText.includes('${nom}'))?.click()`);await s(2200);await photo(n+'-reglages.png')}
await S('Emulation.clearDeviceMetricsOverride');process.exit()
