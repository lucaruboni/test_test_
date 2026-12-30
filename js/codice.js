// Le frasi che la tastiera scrive davvero, tasto per tasto, e l'effetto che hanno sulla pagina nel monitor.
// f = frase, c = la stessa richiesta detta al browser
export const NOMI = { '#d2601f': ['arancione', 'orange'], '#e9e6df': ['color osso', 'bone white'], '#1f6f8b': ['blu Adriatico', 'Adriatic blue'], '#b3202e': ['rosso Lambrusco', 'Lambrusco red'], '#d9a400': ['color ottone', 'brass'] };
export const frasi = (l, acc) => {
  const en = l === 'en', n = NOMI[acc], v = (a, b) => en ? b : a;
  return {
    html: [
      { f: v('Il mio nome, in grande.', 'My name, nice and big.'), c: '<h1>Luca Ruboni</h1>' },
      { f: v('Sotto, quello che faccio.', 'Below it, what I do.'), c: v('<p>Siti e automazioni su misura.</p>', '<p>Websites and automations.</p>') },
      { f: v('E un bottone per chi ha fretta.', 'And a button for busy people.'), c: v('<a href="#lavori">Guarda i lavori</a>', '<a href="#work">See the work</a>') }],
    css: [
      { f: n ? v('Fallo ' + n[0] + '.', 'Make it ' + n[1] + '.') : v('Fallo del mio colore.', 'Make it my colour.'), c: `background: ${acc};` },
      { f: v('Adesso i lavori, in prima fila.', 'Now the work, front row.'), c: 'display: grid;' }],
    sh: [{ f: v('Mettilo online.', 'Put it online.'), c: 'git push' }],
  };
};
// carattere → tasto fisico (+ maiuscole)
const SH = { ':': ';', '"': "'", '?': '/', '!': '1' };
export function tasti(ch) {
  if (ch === '\n') return ['Enter'];
  if (SH[ch]) return [SH[ch], 'ShiftL'];
  if (ch >= 'A' && ch <= 'Z') return [ch.toLowerCase(), 'ShiftL'];
  return [ch];
}
