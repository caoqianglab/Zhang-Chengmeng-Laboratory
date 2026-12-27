/* Synthetic, non-identity labels. Run node tests/identity.test.cjs */
const {readSurvey,calculate}=require('../app/web/identity.js');
const assert=require('node:assert/strict');
const spec={k:5,sep:';',blank:'Missing',declined:'Decline',notAsked:'Skip',compare:true};
const repeat=(v,n=6)=>Array(n).fill(v);
const base=['A','B','C','A;B','A;C','B;C','A;B;C'].flatMap(v=>repeat(v));
const source=[...base,...repeat(''),...repeat('Skip'),...repeat('Decline')];
assert.deepEqual(readSurvey('response\r\nA\r\n\r\nB\r\n').rows,[['A'],[''],['B']])
assert.deepEqual(readSurvey('response\n\n\nA').rows,[[''],[''],['A']])
const parsed=readSurvey('response\r\n'+source.map(x=>'"'+x+'"').join('\r\n')+'\r\n');
assert.equal(parsed.rows.length,60);
const x=calculate(parsed.rows.flat(),spec);
assert.deepEqual([x.multi,x.total,x.answered,x.eligible,x.alternative],[24,72,42,54,48]);
assert.deepEqual(x.cells,[[24,12,12],[12,24,12],[12,12,24]]);
assert.deepEqual(x.missing,{declined:6,notAsked:6,blank:6});
const y=calculate([...base,'Missing'],spec);
assert.equal(y.flow,false);assert.equal(y.eligible,null);assert.equal(y.missing,null);
const z=calculate([...base,'B;B;B'],spec);
assert.equal(z.total,73);assert.equal(z.multi,24);assert.ok(z.dup);
for (const groups of [[1,6,7],[6,2,9],[8,7,4]]) {
 const labels=['A','B','A;B'].flatMap((v,i)=>repeat(v,groups[i]));
 const h=calculate(labels,spec);
 assert.equal(h.withheld,true);assert.equal(h.labels.length,1);assert.equal(h.total,null);assert.equal(h.multi,null);
}
// A three-way intersection is recoverable from all single and pair counts.
const triple=calculate([...base.filter(v=>v!=='A;B;C'),'A;B;C'],spec);
assert.equal(triple.withheld,true);assert.equal(triple.labels.length,2);
assert.equal(triple.total,null);assert.equal(triple.multi,null);
assert.equal(calculate([...base.filter(v=>v!=='A;B;C'),...repeat('A;B;C',5)],spec).labels.length,3);
assert.throws(()=>readSurvey('a,b\n"passage"junk,1'),/quoted/);
assert.throws(()=>readSurvey('a,b\npassage\0,1'),/UTF-8/);
const oneRare=calculate([...base,'RARE'],spec);
assert.ok(!JSON.stringify(oneRare).includes('RARE'));assert.equal(oneRare.total,null);
assert.equal(calculate([...repeat('A'),...repeat('B'),...repeat('A;B')],spec).cells[0][1],6);
assert.throws(()=>calculate([...base,'Skip;A'],spec),/status code/);
assert.throws(()=>calculate([...base,'A;;B'],spec),/Empty choice/);
assert.throws(()=>calculate(base,{...spec,k:4}),/minimum/);
assert.throws(()=>calculate(base,{...spec,blank:'Skip'}),/distinct status/);
assert.throws(()=>readSurvey('a,b\na,b,c'),/lengths/);
assert.throws(()=>readSurvey('a,b\n"oops'),/unfinished/);
assert.deepEqual(readSurvey('col,second\n"c,d","x""y"').rows,[['c,d','x"y']]);
console.log('PASS: denominator sensitivity, deduplication, four-cell suppression, malformed rows, status collisions.');

