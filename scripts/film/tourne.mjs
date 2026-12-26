// tourne2.mjs <fr|en> : tous les plans de l'appli dans une langue (l'appli doit déjà être dans cette langue)
import {readFileSync,writeFileSync} from 'fs';
const lg=process.argv[2],G='1586136828333916162',salon={fr:'1586136829592084532',en:'1586137010186363002'}[lg];
const s=ms=>new Promise(r=>setTimeout(r,ms));const p=(await(await fetch('http://127.0.0.1:9390/json')).json()).find(t=>t.type=='page'&&/discord.com/.test(t.url));
const ws=new WebSocket(p.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const m={};ws.onmessage=e=>{const d=JSON.parse(e.data);m[d.id]?.(d)};
const S=(method,params={})=>new Promise(r=>{m[++id]=r;ws.send(JSON.stringify({id,method,params}))});
const ev=async x=>{const d=await S('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true,userGesture:true});if(d.result?.exceptionDetails)console.log('EXC',(d.result.exceptionDetails.exception?.description||'').slice(0,300));return d.result?.result?.value};
const photo=async n=>{await ev('document.activeElement?.blur()');await S('Input.dispatchMouseEvent',{type:'mouseMoved',x:800,y:4});if(lg=='en')await ev(`(()=>{const T={'bienvenue':'welcome','annonces':'news','aide':'help','captures':'showcase','général':'general','Général':'General','Salons textuels':'Text channels','Salons vocaux':'Voice channels','Welcome to #bienvenue!':'Welcome to #welcome!','Welcome to #aide!':'Welcome to #help!','This is the start of the #bienvenue channel.':'This is the start of the #welcome channel.','This is the start of the #aide channel.':'This is the start of the #help channel.','Message #bienvenue':'Message #welcome','Message #aide':'Message #help','Bienvenue chez Dionysos Glass':'Welcome to Dionysos Glass','English speakers are welcome too. Start here: ':'Start here: '};const w=document.createTreeWalker(document.body,4);let n;while(n=w.nextNode()){const t=n.data.trim();if(T[t])n.data=n.data.replace(t,T[t]);else if(t.startsWith('Un client Discord en verre'))n.data='A Discord client in frosted glass for Linux, Windows and macOS. Here: help, news and your finest themes.';else if(t.startsWith('English speakers'))n.data='Start here: '}})()`);await s(400);const d=await S('Page.captureScreenshot',{format:'png'});writeFileSync(`cap/${lg}-${n}.png`,Buffer.from(d.result.data,'base64'));console.log(lg,n)};
const esc=async()=>{for(const type of['keyDown','keyUp'])await S('Input.dispatchKeyEvent',{type,key:'Escape',code:'Escape',windowsVirtualKeyCode:27});await s(900)};
const va=c=>ev(`Vencord.Webpack.Common.NavigationRouter.transitionTo('/channels/${G}/${c}')`);
await S('Emulation.setDeviceMetricsOverride',{width:1600,height:900,deviceScaleFactor:2.4,mobile:false});
await ev(`(()=>{const c=document.getElementById('tournage')??document.createElement('style');c.id='tournage';document.body.append(c);c.textContent=Object.values(Vencord.Webpack.Common.GuildStore.getGuilds()).filter(g=>g.name!='Dionysos Glass').map(g=>'div:has(> [data-list-item-id="guildsnav___'+g.id+'"]),[data-list-item-id="guildsnav___'+g.id+'"]{visibility:hidden!important}').join('')})()`);
const i='window.__TAURI__.core.invoke';
const theme=async(n,nom)=>{const b=readFileSync(n+'.jpg').toString('base64');await ev(`(async()=>{await ${i}('glass_apply',{settings:{shade:.22,tint:.22,blur:18,accent:'picture',wallpaper:'own'},picture:'${b}'});const css=await ${i}('glass_css');let e=document.getElementById('dionysos-glass-live')??document.createElement('style');e.id='dionysos-glass-live';e.textContent=css;document.body.append(e)})()`);await s(700)};
const [B]=['1586136951499792457'];
if(!process.argv[3])for(const n of ['nuit','vin','verger']){await theme(n);await va(B);await s(2300);await photo(n+'-bienvenue')}
// message supprimé : avant, puis après (vin)
await theme('nuit');await va(salon);await s(2300);await photo('avant');
await ev(`(()=>{const M=Vencord.Webpack.Common.MessageStore.getMessages('${salon}')._array.filter(m=>!m.deleted).at(-1);if(/demain|tomorrow/.test(M.content))return Vencord.Webpack.findByProps('deleteMessage','editMessage').deleteMessage('${salon}',M.id)})()`);await s(2200);await photo('supprime');
// menu de qualité du stream (verger) : ouvert puis annulé, rien n'est partagé
await theme('verger');await s(400);await ev(`(()=>{navigator.mediaDevices.getDisplayMedia({video:true,audio:true}).catch(()=>{});return 1})()`);await s(1800);
await ev(`(()=>{const L=[...document.querySelectorAll('.vc-screen-picker-option-radio')];for(const t of ['Source','120'])L.find(e=>e.innerText.trim()===t)?.querySelector('input')?.click()})()`);await s(700);await photo('stream');await esc();
// plugins puis réglages (nuit, verger)
await theme('vin');await ev(`Vencord.Webpack.Common.SettingsRouter.openUserSettings('vencord_plugins_panel')`);await s(3000);await photo('plugins');
await ev(`Vencord.Webpack.Common.SettingsRouter.openUserSettings('dionysos_glass_panel')`);await s(2500);
for(const [n,nom] of [['verger','Verger'],['nuit','Nuit']]){await ev(`[...document.querySelectorAll('.dg-theme-use')].find(b=>b.innerText.includes('${nom}'))?.click()`);await s(2000);await photo(n+'-reglages')}
await esc();await S('Emulation.clearDeviceMetricsOverride');process.exit()
