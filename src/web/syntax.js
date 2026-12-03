/* Pyss - Hafif, sifir bagimlilikli Python Syntax Highlighter */

(function () {
  const ANAHTAR_KELIMELER = new Set([
    "False", "None", "True", "and", "as", "assert", "async", "await",
    "break", "class", "continue", "def", "del", "elif", "else", "except",
    "finally", "for", "from", "global", "if", "import", "in", "is",
    "lambda", "nonlocal", "not", "or", "pass", "raise", "return", "try",
    "while", "with", "yield",
  ]);

  const YERLESIKLER = new Set([
    "abs", "all", "any", "bool", "dict", "enumerate", "filter", "float",
    "input", "int", "isinstance", "len", "list", "map", "max", "min",
    "open", "print", "range", "round", "set", "sorted", "str", "sum",
    "super", "tuple", "type", "zip", "self",
  ]);

  function kacisHtml(metin) {
    return String(metin)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function pythonRenklendir(kod) {
    const kaynak = String(kod || "");
    const parcalar = [];
    let i = 0;
    const n = kaynak.length;

    while (i < n) {
      const ch = kaynak[i];

      // 1. Yorum satiri (# ...)
      if (ch === "#") {
        let son = kaynak.indexOf("\n", i);
        if (son === -1) son = n;
        parcalar.push(`<span class="tok-comment">${kacisHtml(kaynak.slice(i, son))}</span>`);
        i = son;
        continue;
      }

      // 2. Metinler (f"...", r'...', """...""", '...')
      const onEkMi =
        /[fFrRbBuU]/.test(ch) &&
        i + 1 < n &&
        (kaynak[i + 1] === '"' || kaynak[i + 1] === "'");

      if (ch === '"' || ch === "'" || onEkMi) {
        const bas = i;
        if (onEkMi) i += 1;
        const tirnak = kaynak[i];
        const uclu = kaynak.slice(i, i + 3) === tirnak.repeat(3);
        i += uclu ? 3 : 1;

        while (i < n) {
          if (!uclu && kaynak[i] === "\n") break;
          if (kaynak[i] === "\\") {
            i += 2;
            continue;
          }
          if (uclu && kaynak.slice(i, i + 3) === tirnak.repeat(3)) {
            i += 3;
            break;
          }
          if (!uclu && kaynak[i] === tirnak) {
            i += 1;
            break;
          }
          i += 1;
        }
        parcalar.push(`<span class="tok-string">${kacisHtml(kaynak.slice(bas, i))}</span>`);
        continue;
      }

      // 3. Sayilar
      if (/[0-9]/.test(ch) && (i === 0 || !/[A-Za-z0-9_]/.test(kaynak[i - 1]))) {
        let son = i + 1;
        while (son < n && /[0-9._]/.test(kaynak[son])) son += 1;
        parcalar.push(`<span class="tok-number">${kacisHtml(kaynak.slice(i, son))}</span>`);
        i = son;
        continue;
      }

      // 4. Tanimlayicilar / Anahtar kelimeler / Yerlesik fonksiyonlar
      if (/[A-Za-z_çğıöşüÇĞİÖŞÜ]/.test(ch)) {
        let son = i + 1;
        while (son < n && /[A-Za-z0-9_çğıöşüÇĞİÖŞÜ]/.test(kaynak[son])) son += 1;
        const kelime = kaynak.slice(i, son);

        if (ANAHTAR_KELIMELER.has(kelime)) {
          parcalar.push(`<span class="tok-kw">${kacisHtml(kelime)}</span>`);
        } else if (YERLESIKLER.has(kelime)) {
          parcalar.push(`<span class="tok-builtin">${kacisHtml(kelime)}</span>`);
        } else if (son < n && kaynak[son] === "(") {
          parcalar.push(`<span class="tok-fn">${kacisHtml(kelime)}</span>`);
        } else {
          parcalar.push(kacisHtml(kelime));
        }
        i = son;
        continue;
      }

      // 5. Operatorler ve parantezler
      if ("+-*/%=<>!&|:()[]{}".includes(ch)) {
        parcalar.push(`<span class="tok-op">${kacisHtml(ch)}</span>`);
        i += 1;
        continue;
      }

      parcalar.push(kacisHtml(ch));
      i += 1;
    }

    // Son bos satir gorunurlugu icin ekstra bosluk birak (textarea ile birebir yukseklik)
    if (kaynak.endsWith("\n") || kaynak.length === 0) {
      parcalar.push(" ");
    }

    return parcalar.join("");
  }

  window.pyssHighlight = pythonRenklendir;
})();
