/* Losslessly restore the full browser audit without repeating long data URLs. */
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const bundle=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(__dirname,'premium-rendering-audit.bundle.json.gz'))));
const prefix='__retainedLongStringV378:';
function string(s){if(!s.startsWith(prefix))return s;const result=bundle.strings[s.slice(prefix.length)];assert.equal(typeof result,'string');return result;}
function restore(q){if(typeof q==='string')return string(q);if(Array.isArray(q))return q.map(restore);if(q&&typeof q==='object'){const out=Object.create(null);for(const[k,v]of Object.entries(q))out[string(k)]=restore(v);return out;}return q;}
const text=JSON.stringify(restore(bundle.structure),null,2);
assert.equal(Buffer.byteLength(text),bundle.originalBytes);
assert.equal(crypto.createHash('sha256').update(text).digest('hex'),bundle.originalSHA256);
if(process.argv[2])fs.writeFileSync(process.argv[2],text,{flag:'wx'});
console.log('PASS exact original browser audit:',bundle.originalBytes,'bytes, SHA256',bundle.originalSHA256);
