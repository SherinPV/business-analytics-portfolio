// Smoke-test dashboard calculations and filter switching without browser dependencies.
// This tests code paths and DOM output, not visual layout.
const fs=require('fs'), vm=require('vm'), assert=require('assert');
const html=fs.readFileSync('dashboard.html','utf8');
const script=html.split('<script>')[1].split('</script>')[0];
const els=new Map();
const ctx=new Proxy({}, {get:(t,k)=>typeof t[k]!=='undefined'?t[k]:(()=>{}),set:(t,k,v)=>(t[k]=v,true)});
function element(id){if(!els.has(id)){let obj={id,value:id==='yr'?'2025':id==='scope'?'All':'',textContent:'',innerHTML:'',classList:{toggle(){}},setAttribute(){},getBoundingClientRect(){return{width:720}},getContext(){return ctx}};els.set(id,obj)}return els.get(id);}
const sandbox={document:{getElementById:element},window:{devicePixelRatio:1,addEventListener(){}},Intl,console,Math,Number,Object,Set};
vm.runInNewContext(script,sandbox);
assert(element('cards').innerHTML.includes('Delivered revenue'));
assert(element('cards').innerHTML.includes('125.6%'));
element('scope').value='South';element('scope').onchange();
assert(element('table').innerHTML.includes('South')&&!element('table').innerHTML.includes('West'));
element('scope').value='All';element('eduBtn').onclick();
assert(element('cards').innerHTML.includes('4,092'));assert(element('cards').innerHTML.includes('28.3%'));
element('scope').value='Branch C';element('scope').onchange();
assert(element('table').innerHTML.includes('Branch C')&&!element('table').innerHTML.includes('Branch A'));
element('yr').value='2024';element('yr').onchange();
console.log('Dashboard calculation and filter smoke tests passed.');
