const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('KSELENIA-demo.html','utf8');
assert(!html.includes('type="date"'));
class Element{constructor(){this.value='';this.children=[];this.style={};this.classList={toggle(){}}}replaceChildren(...a){this.children=a;this.value=a[0]?.value??''}add(o){this.children.push(o)}append(...a){this.children.push(...a)}setAttribute(){}scrollIntoView(){}}
const nodes={};const get=id=>nodes[id]??=new Element();
const art=new Element();
const context={Intl,Date,console,document:{documentElement:{},getElementById:get,querySelectorAll:()=>[],querySelector:()=>art,createElement:()=>new Element()},Option:function(text,value){this.text=text;this.value=value},FormData:function(){return Object.entries(context.data)}};
vm.createContext(context);vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],context);
assert(get('date').children.length>45);
for(const o of get('date').children.slice(1)){assert(!/20\d\d/.test(o.text));assert.notEqual(new Date(o.value+'T12:00:00Z').getUTCDay(),0)}
const date=get('date').children.find(o=>o.value&&new Date(o.value+'T12:00:00Z').getUTCDay()===6).value;
get('date').value=date;get('date').onchange();assert.equal(get('time').children.at(-1).value,'14:30');
get('time').value='12:00';get('ru').onclick();assert.equal(get('date').value,date);assert.equal(get('time').value,'12:00');
get('services').children[0].onclick();
const future=get('date').children.at(-1).value;
context.data={service:'0',date:future,time:'12:00',name:'Demo',phone:'+372 5555 1234',comment:'Test'};
get('booking').onsubmit({preventDefault(){},target:{}});
assert.equal(get('success').style.display,'block');assert(get('message').textContent.includes('Demo'));
console.log('PASS: JS syntax, 60-day range, no year entry, Sundays excluded, Saturday times, language switch preserves date/time, demo submission.');
