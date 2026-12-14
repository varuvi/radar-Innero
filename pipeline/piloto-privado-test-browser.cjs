const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),assert=require('node:assert/strict'),puppeteer=require('puppeteer');
function archivo(sufijo) {
  const path = require('node:path');
  const nombres = fs.readdirSync(__dirname).filter(n => n.endsWith('piloto-privado-' + sufijo));
  if (nombres.length !== 1) throw new Error('Se esperaba un archivo del piloto: ' + sufijo);
  return path.join(__dirname, nombres[0]);
}
const src=fs.readFileSync(archivo('Index.html'),'utf8');
const evidencia=fs.mkdtempSync(path.join(os.tmpdir(),'radar-piloto-'));
const fixtures={revision:2,sectores:['Tecnología','Energía'],lote:{fecha:'2026-12-14',sectores:[{nombre:'Tecnología',noticias:[{titulo:'Titular de ejemplo',fuente:'Fuente ficticia',publicada:'2026-12-14',url:'https://example.com',resumen:'Esta noticia solo sirve para probar el panel.'}]},{nombre:'Energía',noticias:[],motivo:'Sin novedades verificadas en esta prueba.'}]}};
const stub=`<script>
var mock=${JSON.stringify(fixtures)};
window.google={script:{run:{withSuccessHandler(ok){return {withFailureHandler(bad){return {
leer(){setTimeout(()=>ok(mock),0)},
guardar(revision,op,p){if(op==='sectores'){mock={revision:revision+1,sectores:p,lote:null};setTimeout(()=>ok(mock),0)}else setTimeout(()=>bad({message:'Lote de ejemplo rechazado.'}),0)}
}}}}}}};
</script>`;
(async()=>{const b=await puppeteer.launch({headless:true,args:['--no-sandbox']});try{const p=await b.newPage();let err=[];p.on('pageerror',e=>{err.push(e.message);console.error(e.message)});for(const w of [320,390,1280])for(const v of ['noticias','configuracion']){await p.setViewport({width:w,height:900});await p.goto('about:blank');await p.setContent(src.replace('<?= vista ?>',v).replaceAll('<?= base ?>','').replace('<script>',stub+'<script>'));await p.waitForFunction(()=>document.querySelector('#estado').textContent.includes('conectado'),{timeout:2000});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));if(w!==320)await p.screenshot({path:path.join(evidencia,`piloto-${v}-${w}.png`)});if(v==='configuracion'){await p.$eval('#sectores',e=>e.value='Tecnología\nLogística');await p.click('#guardar-sectores');await p.waitForFunction(()=>document.querySelector('#estado').textContent.includes('Guardado'));await p.click('#guardar-lote');await p.waitForFunction(()=>document.querySelector('#estado').dataset.error==='true');}}assert.deepEqual(err,[]);console.log('OK: 320/390/1280 px, ambas vistas, guardado, error visible, sin desbordamiento ni errores JS.');console.log(evidencia);}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
