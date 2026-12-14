const KEY = 'radar.pilot.v1';
const MAX = 8500;
const SECTORES = ['Tecnología', 'Energía'];

function doGet(e) {
  const p = (e && e.parameter || {}).vista;
  const t = HtmlService.createTemplateFromFile('Index');
  t.vista = p === 'configuracion' ? p : 'noticias';
  t.base = ScriptApp.getService().getUrl();
  return t.evaluate().setTitle('Radar Innero | Piloto privado')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

function inicial_() { return {revision: 0, sectores: SECTORES.slice(), lote: null}; }
function modelo_() {
  const raw = PropertiesService.getScriptProperties().getProperty(KEY);
  if (!raw) return inicial_();
  const state = JSON.parse(raw);
  if (!Number.isInteger(state.revision) || !Array.isArray(state.sectores)) throw new Error('No se reconoce el estado guardado.');
  return state;
}
function leer() { return modelo_(); }
function texto_(x, max) {
  if (typeof x !== 'string' || !x.trim() || x.length > max) throw new Error('Campo vacío o demasiado largo.');
  return x.trim();
}
function dia_(x) {
  if (typeof x !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(x)) throw new Error('Fecha incorrecta.');
  const d = new Date(x + 'T00:00:00Z');
  if (!Number.isFinite(+d) || d.toISOString().slice(0, 10) !== x) throw new Error('Fecha incorrecta.');
  return x;
}
function hoy_() { return Utilities.formatDate(new Date(), 'Europe/Madrid', 'yyyy-MM-dd'); }
function validarLote_(b, sectores) {
  if (!b || typeof b !== 'object' || !Array.isArray(b.sectores) || b.sectores.length !== sectores.length) throw new Error('Incluye todos los sectores una sola vez.');
  const fecha = dia_(b.fecha);
  if (fecha !== hoy_()) throw new Error('El lote debe llevar la fecha de hoy en Madrid.');
  const vistos = new Set();
  const salida = b.sectores.map(s => {
    if (!s || !sectores.includes(s.nombre) || vistos.has(s.nombre) || !Array.isArray(s.noticias) || s.noticias.length > 2) throw new Error('Sector inválido, duplicado o con más de dos noticias.');
    vistos.add(s.nombre);
    const noticias = s.noticias.map(n => {
      const enlace = texto_(n.url, 300);
      if (!/^https:\/\/[a-z\d.-]+(?:[/?#][^\s]*)?$/i.test(enlace)) throw new Error('Usa enlaces HTTPS sin credenciales.');
      const publicada = dia_(n.publicada);
      if (publicada > fecha) throw new Error('Una noticia tiene fecha futura.');
      return {titulo: texto_(n.titulo, 130), fuente: texto_(n.fuente, 60), publicada, url: enlace, resumen: texto_(n.resumen, 240)};
    });
    return {nombre: s.nombre, noticias, motivo: noticias.length ? '' : texto_(s.motivo, 120)};
  });
  return {fecha, sectores: salida};
}
function guardar(revision, operacion, payload) {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(4000)) throw new Error('Guardado ocupado. Reintenta.');
  try {
    const state = modelo_();
    if (revision !== state.revision) throw new Error('La otra pestaña guardó cambios. Recarga antes de continuar.');
    if (operacion === 'sectores') {
      if (!Array.isArray(payload) || payload.length < 1 || payload.length > 3) throw new Error('Usa de uno a tres sectores ficticios.');
      const s = payload.map(x => texto_(x, 30));
      if (new Set(s).size !== s.length) throw new Error('Los sectores no pueden repetirse.');
      if (JSON.stringify(s) !== JSON.stringify(state.sectores)) state.lote = null;
      state.sectores = s;
    } else if (operacion === 'lote') {
      if (typeof payload !== 'string' || payload.length > MAX) throw new Error('Lote demasiado grande.');
      let parsed;
      try { parsed = JSON.parse(payload); } catch (e) { throw new Error('El lote no es JSON válido.'); }
      state.lote = validarLote_(parsed, state.sectores);
    } else { throw new Error('Operación desconocida.'); }
    state.revision += 1;
    const serial = JSON.stringify(state);
    if (Utilities.newBlob(serial).getBytes().length > MAX) throw new Error('El lote supera el máximo de almacenamiento del piloto.');
    PropertiesService.getScriptProperties().setProperty(KEY, serial);
    return state;
  } finally { lock.releaseLock(); }
}
