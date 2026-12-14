"use strict";
// Pulsanti e caselle che salvano sul server: il valore scelto si vede subito, al clic, e resta finché il server non lo
// conferma. Senza, un messaggio di stato partito prima del salvataggio riportava per un attimo il valore vecchio.
const Held = (() => {
  const map = new Map();
  return {
    // saving: promessa del salvataggio. Se fallisce torna a valere lo stato del server
    set(key, value, saving) {
      const h = { value, saved: false };
      map.set(key, h);
      const drop = () => { if (map.get(key) === h) map.delete(key); };
      saving.then(() => { h.saved = true; setTimeout(drop, 1500); }, drop);
    },
    // valore da mostrare, dato quello dell'ultimo stato del server
    get(key, server) {
      const h = map.get(key);
      if (!h) return server;
      if (h.saved && h.value === server) map.delete(key);   // confermato
      return h.value;
    },
  };
})();
