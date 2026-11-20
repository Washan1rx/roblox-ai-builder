const fs=require('fs'),cp=require('child_process'),{pathToFileURL}=require('url'),path=require('path');
const dir='C:/Users/vladr/Videos/NVIDIA/Desktop';const files=fs.readdirSync(dir).filter(f=>/2026\.11\.(02.*copy|05 - 02\.)/.test(f) || (f.includes('2026.11.02') && f.includes(String.fromCharCode(8212)))).sort();let video;
const edge=cp.spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless','--disable-gpu','--no-first-run','--allow-file-access-from-files','--remote-debugging-port=0','--user-data-dir='+path.resolve('work/edge1057552658'),'about:blank'],{stdio:'ignore',windowsHide:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{try{
let f='work/edge1057552658/DevToolsActivePort'; for(let i=0;!fs.existsSync(f)&&i<50;i++)await sleep(200);
let port=fs.readFileSync(f,'utf8').split(/\s/)[0], tab=(await (await fetch('http://127.0.0.1:'+port+'/json')).json()).find(t=>t.type==="page");
const server=require("http").createServer((q,r)=>{if(!q.url.startsWith("/v?")){r.setHeader('Content-Type','text/html');r.end('<video preload="auto" src="/v?'+Date.now()+'"></video>');return;}let n=fs.statSync(video).size;let a=Number(q.headers.range?.match(/\d+/)?.[0]||0);r.writeHead(206,{"Content-Type":"video/mp4","Accept-Ranges":"bytes","Content-Length":n-a,"Content-Range":"bytes "+a+"-"+(n-1)+"/"+n});fs.createReadStream(video,{start:a}).pipe(r);});await new Promise(r=>server.listen(0,"127.0.0.1",r));server.unref();let ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
let id=0;function cmd(method,params){let n=++id;return new Promise((r,j)=>{let h=e=>{let x=JSON.parse(e.data);if(x.id===n){ws.removeEventListener('message',h);x.error?j(x.error):r(x.result)}};ws.addEventListener('message',h);ws.send(JSON.stringify({id:n,method,params}));});}
for(let [index,name] of files.entries()){video=path.join(dir,name);
await cmd('Page.navigate',{url:'http://127.0.0.1:'+server.address().port+'/?'+index});await sleep(550);
async function ev(expression){let x=await cmd('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(x.exceptionDetails)throw x.exceptionDetails;return x.result.value;}
console.log(await ev('location.href + document.body.innerHTML.slice(0,200)'));let meta=await ev('(()=>{let v=document.querySelector("video");return [v.duration,v.videoWidth,v.videoHeight,v.error?.message]})()');console.log(meta);
let [duration]=meta;if(!duration)return;
console.log(index,name);let groups=Array.from({length:12},(_,i)=>.08+i*(duration-.22)/11);
for(let b=0;b<groups.length;b+=12){let times=groups.slice(b,b+12).filter(t=>t<duration);
let data=await ev(`(async()=>{let v=document.querySelector("video"),c=document.createElement("canvas");c.width=1200;c.height=Math.ceil(${times.length}/3)*240;let g=c.getContext("2d");for(let [i,t] of ${JSON.stringify(times)}.entries()){await new Promise(r=>{v.onseeked=r;v.currentTime=t});let x=i%3*400,y=Math.floor(i/3)*240;g.save();g.translate(x+400,y+225);g.rotate(Math.PI);g.drawImage(v,0,0,400,225);g.restore();g.save();g.translate(x+180,y+225);g.rotate(Math.PI);g.drawImage(v,v.videoWidth*.82,0,v.videoWidth*.18,v.videoHeight*.18,0,0,180,100);g.restore();g.fillStyle="white";g.font="15px sans-serif";g.fillText(t.toFixed(2),x+5,y+239);}return c.toDataURL("image/jpeg",.86)})()`);
fs.writeFileSync('work/clip'+index+'.jpg',Buffer.from(data.split(',')[1],'base64'));}
} ws.close();
}finally{edge.kill()}})().catch(e=>{console.error(e);process.exit(1)});







