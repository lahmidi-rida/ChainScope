const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const html=fs.readFileSync('Offline-Studio.html','utf8')
const controls={}
function element(){
 return {options:[],add(option){this.options.push(option)},replaceChildren(){this.options=[]}}
}
for(const [,name] of html.matchAll(/ id="([^"]+)"/g))controls[name]=element()
const context=vm.createContext({document:{getElementById:id=>controls[id]},Option:function(label,value){this.label=label;this.value=value}})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],context)
assert.equal(controls.journey.options.length,2)
assert.equal(controls.journey.selectedIndex,1)
controls.filter.value='Route only'
controls.journey.value='0'
controls.journey.onchange()
assert.equal(controls.title.textContent,'3 transfers')
controls.journey.value='1'
controls.journey.onchange()
assert.equal(controls.title.textContent,'1 transfer')
controls.threshold.value='9000'
controls.threshold.oninput()
assert.equal(controls.journey.disabled,true)
controls.reset.onclick()
assert.equal(controls.journey.disabled,false)
console.log('Arrival selection, route filtering, threshold and reset passed')
const evaluate=expression=>vm.runInContext(expression,context)
for(let t=0;t<80;t++){
 const snapshot=evaluate('snapshot('+t+')')
 assert.equal([...snapshot.values()].reduce((sum,r)=>sum+r.balance,0),2000000)
 for(const row of snapshot.values()){
   assert.equal(row.balance,100000+row.inflow-row.outflow)
   assert(row.balance>=0)
 }
}
assert(evaluate('rows.every(r=>snapshot(79).get(r[3]).balance===r[6])'))
assert.equal(evaluate("snapshot(79).get('W03').balance-snapshot(78).get('W03').balance"),8000)
controls.cut.value='0'
controls.cut.oninput()
assert.equal(evaluate('output()[1][6]'),101095)
const before=controls.accounts.innerHTML
controls.threshold.value='9000'
controls.threshold.oninput()
assert.equal(controls.accounts.innerHTML,before)
console.log('80 balance snapshots, supply conservation, cutoff CSV and filter independence passed')
