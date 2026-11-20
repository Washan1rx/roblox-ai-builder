const fs=require('fs'),cp=require('child_process'),{pathToFileURL}=require('url'),path=require('path');
const video='C:/Users/vladr/Videos/NVIDIA/Roblox Studio/Roblox Studio 2026.11.05 - 16.13.35.07.mp4';
const edge=cp.spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless','--disable-gpu','--no-first-run','--allow-file-access-from-files','--remote-debugging-port=0','--user-data-dir='+path.resolve('work/edge1928181717'),'about:blank'],{stdio:'ignore',windowsHide:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{try{
let f='work/edge1928181717/DevToolsActivePort'; for(let i=0;!fs.existsSync(f)&&i<50;i++)await sleep(200);
let port=fs.readFileSync(f,'utf8').split(/\s/)[0], tab=(await (await fetch('http://127.0.0.1:'+port+'/json')).json()).find(t=>t.type==="page");
const server=require("http").createServer((q,r)=>{if(q.url!=="/v"){r.setHeader('Content-Type','text/html');r.end('<video preload="auto" src="/v"></video>');return;}let n=fs.statSync(video).size;let a=Number(q.headers.range?.match(/\d+/)?.[0]||0);r.writeHead(206,{"Content-Type":"video/mp4","Accept-Ranges":"bytes","Content-Length":n-a,"Content-Range":"bytes "+a+"-"+(n-1)+"/"+n});fs.createReadStream(video,{start:a}).pipe(r);});await new Promise(r=>server.listen(0,"127.0.0.1",r));server.unref();let ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
let id=0;function cmd(method,params){let n=++id;return new Promise((r,j)=>{let h=e=>{let x=JSON.parse(e.data);if(x.id===n){ws.removeEventListener('message',h);x.error?j(x.error):r(x.result)}};ws.addEventListener('message',h);ws.send(JSON.stringify({id:n,method,params}));});}
fs.writeFileSync('work/view.html','<video preload="auto" src="'+pathToFileURL(video).href+'"></video>');
await cmd('Page.navigate',{url:'http://127.0.0.1:'+server.address().port});await sleep(2500);
async function ev(expression){let x=await cmd('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(x.exceptionDetails)throw x.exceptionDetails;return x.result.value;}
console.log(await ev('location.href + document.body.innerHTML.slice(0,200)'));let meta=await ev('(()=>{let v=document.querySelector("video");return [v.duration,v.videoWidth,v.videoHeight,v.error?.message]})()');console.log(meta);
let [duration]=meta;if(!duration)return;
let groups=Array.from({length:12},(_,i)=>.1+i*(duration-.24)/11);
for(let b=0;b<groups.length;b+=12){let times=groups.slice(b,b+12).filter(t=>t<duration);
let data=await ev(`(async()=>{let v=document.querySelector("video"),c=document.createElement("canvas");c.width=1200;c.height=Math.ceil(${times.length}/3)*240;let g=c.getContext("2d");for(let [i,t] of ${JSON.stringify(times)}.entries()){await new Promise(r=>{v.onseeked=r;v.currentTime=t});let x=i%3*400,y=Math.floor(i/3)*240;g.save();g.translate(x+400,y+225);g.rotate(Math.PI);g.drawImage(v,0,0,400,225);g.restore();g.save();g.translate(x+180,y+225);g.rotate(Math.PI);g.drawImage(v,v.videoWidth*.82,0,v.videoWidth*.18,v.videoHeight*.18,0,0,180,100);g.restore();g.fillStyle="white";g.font="15px sans-serif";g.fillText(t.toFixed(2),x+5,y+239);}return c.toDataURL("image/jpeg",.86)})()`);
fs.writeFileSync('work/brakebounce'+b+'.jpg',Buffer.from(data.split(',')[1],'base64'));}
ws.close();
}finally{edge.kill()}})().catch(e=>{console.error(e);process.exit(1)});









