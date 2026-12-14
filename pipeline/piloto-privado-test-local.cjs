const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
function archivo(sufijo) {
  const path = require('node:path');
  const nombres = fs.readdirSync(__dirname).filter(n => n.endsWith('piloto-privado-' + sufijo));
  if (nombres.length !== 1) throw new Error('Se esperaba un archivo del piloto: ' + sufijo);
  return path.join(__dirname, nombres[0]);
}
const hoy=()=>new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Madrid',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
let raw;
const ctx=vm.createContext({PropertiesService:{getScriptProperties:()=>({getProperty:()=>raw,setProperty:(k,v)=>{raw=v}})},LockService:{getScriptLock:()=>({tryLock:()=>true,releaseLock(){}})},Utilities:{formatDate:hoy,newBlob:s=>({getBytes:()=>Buffer.from(s)})}});
vm.runInContext(fs.readFileSync(archivo('Code.gs'),'utf8'),ctx);
assert.equal(ctx.leer().revision,0);
assert.equal(ctx.guardar(0,'sectores',['Medios','Logística']).revision,1);
assert.throws(()=>ctx.guardar(0,'sectores',['Error']),/Recarga/);
assert.throws(()=>ctx.guardar(1,'sectores',['Medios','Medios']),/repetirse/);
const make=(url='https://example.com/')=>JSON.stringify({fecha:hoy(),sectores:[{nombre:'Medios',noticias:[{titulo:'Titular ficticio',fuente:'Ejemplo',publicada:hoy(),url,resumen:'Texto sintético.'}]},{nombre:'Logística',noticias:[],motivo:'Sin novedades'}]});
assert.throws(()=>ctx.guardar(1,'lote',make('javascript:alert(1)')),/HTTPS/);
assert.throws(()=>ctx.guardar(1,'lote',make().replace(hoy(),'2026-02-31')),/Fecha/);
assert.throws(()=>ctx.guardar(1,'lote',make().replace(hoy(),'2000-01-01')),/hoy/);
assert.equal(ctx.guardar(1,'lote',make()).lote.sectores.length,2);
assert.equal(ctx.leer().revision,2);
assert.equal(ctx.guardar(2,'sectores',['Salud']).lote,null);
assert.equal(JSON.parse(fs.readFileSync(archivo('appsscript.json'))).webapp.access,'MYSELF');
console.log('OK: persistencia local simulada, fecha Madrid, concurrencia, validación, invalidación y manifest privado.');
