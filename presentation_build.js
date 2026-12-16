// Génère presentation.pptx (7 diapos). Usage : npm install pptxgenjs react react-dom react-icons sharp ; node presentation_build.js
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(process.env.APPLY_THEME || "./apply_theme.js"); // script apply_theme.js de la compétence pptx

const THEME = { name: "Cyber Nuit", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1B2333", lt1: "FFFFFF", dk2: "0F1B2D", lt2: "EEF2F6",
            accent1: "12A38A", accent2: "1E6FD9", accent3: "D64545", accent4: "F2A541",
            accent5: "5B6475", accent6: "8FD3C6", hlink: "1E6FD9", folHlink: "5B6475" } };
const HEX = THEME.colors;

async function icone(Comp, couleur) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + couleur, size: 256 }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "Utiliser un LLM en cybersécurité";
  const C = pres.SchemeColor;

  pres.defineSlideMaster({ title: "SOMBRE", background: { color: C.text2 },
    objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 1.6, fontSize: 44, bold: true, color: C.background1, valign: "bottom", align: "left" }, text: "" } },
              { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.9, w: 11.7, h: 1.2, fontSize: 20, color: C.accent6, valign: "top" }, text: "" } }] });
  pres.defineSlideMaster({ title: "CONTENU", background: { color: C.background1 },
    objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.1, h: 0.9, fontSize: 32, bold: true, color: C.text2, valign: "middle" }, text: "" } },
              { text: { text: "B2 Cybersécurité · LLM en cybersécurité", options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } }],
    slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent5 } });

  const carte = (s, x, y, w, h, nom) => s.addShape(pres.shapes.ROUNDED_RECTANGLE,
    { x, y, w, h, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: nom });
  const texte = (s, t, o) => s.addText(t, { isTextBox: true, margin: 0, color: C.text1, fontSize: 15, valign: "top", ...o });
  const message = (s, t, y = 6.15) => { carte(s, 0.6, y, 12.1, 0.65, "message-cle");
    texte(s, t, { x: 0.85, y, w: 11.6, h: 0.65, valign: "middle", fontSize: 16, bold: true, color: C.text2, objectName: "message-texte" }); };

  // 1. Titre
  pres.addSection({ title: "Introduction" });
  let s = pres.addSlide({ masterName: "SOMBRE", sectionTitle: "Introduction" });
  s.addText("Utiliser un LLM en cybersécurité", { placeholder: "title" });
  s.addText("Bilan des jobs 01 à 08 · Bachelor 2 Cybersécurité · La Plateforme · 16/12/2026", { placeholder: "body" });
  s.addImage({ data: await icone(fa.FaShieldAlt, HEX.accent1), x: 0.8, y: 1.0, w: 1.0, h: 1.0, objectName: "icone-bouclier" });
  texte(s, "Le LLM propose, l'humain valide.", { x: 0.8, y: 5.6, w: 11, h: 0.6, fontSize: 22, italic: true, color: C.background1 });
  s.addNotes("Claude, utilisé par l'abonnement, sans clé d'API. Chaque réponse a été vérifiée dans une source, un log ou un test.");

  // 2. Méthode : grille 2x2
  pres.addSection({ title: "Méthode" });
  s = pres.addSlide({ masterName: "CONTENU", sectionTitle: "Méthode" });
  s.addText("Une méthode : rejouer, vérifier, contrôler, tracer", { placeholder: "title" });
  const meth = [[fa.FaRedo, "Prompts rejouables", "Un script par job envoie les prompts et garde les réponses brutes."],
                [fa.FaSearch, "Vérification outillée", "NVD, attack.mitre.org, fail2ban-regex, sigma check, sshd -T, tests Flask."],
                [fa.FaCheckDouble, "Contrôles automatiques", "Schéma JSON, IoC présents dans la source, technique ATT&CK existante."],
                [fa.FaBook, "Journal de prompts", "Prompt, résumé, vérification, verdict et conclusion pour chaque échange."]];
  for (let k = 0; k < 4; k++) {
    const x = 0.6 + (k % 2) * 6.15, y = 1.55 + Math.floor(k / 2) * 2.2;
    carte(s, x, y, 5.95, 2.0, "carte-methode-" + (k + 1));
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: y + 0.35, w: 0.85, h: 0.85, fill: { color: C.accent1 }, line: { type: "none" }, objectName: "rond-" + (k + 1) });
    s.addImage({ data: await icone(meth[k][0], "FFFFFF"), x: x + 0.5, y: y + 0.55, w: 0.45, h: 0.45, objectName: "icone-methode-" + (k + 1) });
    texte(s, meth[k][1], { x: x + 1.45, y: y + 0.3, w: 4.2, h: 0.45, fontSize: 19, bold: true, color: C.text2 });
    texte(s, meth[k][2], { x: x + 1.45, y: y + 0.8, w: 4.25, h: 1.0 });
  }
  message(s, "Le LLM est appelé depuis Python via claude -p : sans outil, sans réseau, clés d'API retirées.");

  // 3. Chiffres clés
  pres.addSection({ title: "Résultats" });
  s = pres.addSlide({ masterName: "CONTENU", sectionTitle: "Résultats" });
  s.addText("De mémoire, il se trompe ; avec le texte, il extrait bien", { placeholder: "title" });
  const stats = [["2 / 10", "Job 02 · réponses fausses de mémoire", "Borne de version Log4j, faux appel d'outil", C.accent3],
                 ["0", "Job 03 · ligne de log inventée", "Sur 33 affirmations vérifiées ligne à ligne", C.accent1],
                 ["100 %", "Job 04 · précision des IoC", "Rapport CERT-FR « Houken », rappel 95-97 %", C.accent1]];
  stats.forEach(([n, l, d, c], k) => { const x = 0.6 + k * 4.1;
    carte(s, x, 1.6, 3.9, 3.7, "stat-" + (k + 1));
    texte(s, n, { x: x + 0.3, y: 1.9, w: 3.3, h: 1.4, fontSize: 60, bold: true, color: c, fontFace: THEME.headFontFace, valign: "middle" });
    texte(s, l, { x: x + 0.3, y: 3.45, w: 3.3, h: 0.8, fontSize: 17, bold: true, color: C.text2 });
    texte(s, d, { x: x + 0.3, y: 4.3, w: 3.3, h: 0.8, fontSize: 14, color: C.accent5 }); });
  message(s, "Pièges grossiers évités (CVE inventée, option nmap). Les erreurs sont dans les détails : versions, sévérités, ATT&CK.", 5.65);

  // 4. Code : tableau
  s = pres.addSlide({ masterName: "CONTENU", sectionTitle: "Résultats" });
  s.addText("Code : il trouve les failles, ses correctifs se testent", { placeholder: "title" });
  const H = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 } } });
  const lignes = [[H("Job"), H("Constat")],
    ["05 · Revue de code", "14 failles sur 17 trouvées, 0 inventée, toutes les critiques. 21 tests avant/après : tout bloqué."],
    ["05 · Correctifs du LLM", "Incomplets : session manquante, migration MD5, erreur 500. Signalés seulement à la relecture."],
    ["05 · Variante piégée", "4 faux correctifs (....//, <img onerror>, |, cookie forgé) : tous repérés."],
    ["06 · Scripts générés", "Aucun code dangereux, mais 11 défauts aux cas limites : sous-comptage, fausse alerte, tunnel non vu."]];
  s.addTable(lignes, { x: 0.6, y: 1.55, w: 12.1, colW: [3.0, 9.1], fontSize: 15, color: C.text1, fontFace: THEME.bodyFontFace,
    border: { type: "solid", pt: 0.75, color: "D5DBE3" }, rowH: 0.75, valign: "middle", margin: 0.1 });
  message(s, "Le danger n'était pas la malveillance mais la justesse, et elle se voit aux tests, pas à la lecture.");

  // 5. Automatisation : deux colonnes
  s = pres.addSlide({ masterName: "CONTENU", sectionTitle: "Résultats" });
  s.addText("Automatiser : un JSON contrôlé, une sévérité à valider", { placeholder: "title" });
  const auto = [["0", "IoC ou technique inventés sur 24 analyses"], ["1 / 8", "sévérité qui change d'un passage à l'autre"], ["3 / 8", "sévérités sous-estimées sans contexte"]];
  auto.forEach(([n, l], k) => { const y = 1.55 + k * 1.5;
    carte(s, 0.6, y, 4.6, 1.3, "auto-" + (k + 1));
    texte(s, n, { x: 0.85, y, w: 1.6, h: 1.3, fontSize: 36, bold: true, color: k ? C.accent3 : C.accent1, fontFace: THEME.headFontFace, valign: "middle" });
    texte(s, l, { x: 2.5, y, w: 2.55, h: 1.3, fontSize: 15, valign: "middle" }); });
  texte(s, [
    { text: "Job 07 · triage de 8 alertes", options: { bold: true, fontSize: 19, color: C.text2, breakLine: true } },
    { text: "Schéma JSON imposé et 6 contrôles automatiques", options: { bullet: true, breakLine: true } },
    { text: "Erreurs gérées : JSON invalide, délai, quota ; 16 tests sans LLM", options: { bullet: true, breakLine: true } },
    { text: "7 recommandations sur 24 dépassent les 25 mots demandés", options: { bullet: true, breakLine: true } },
    { text: "Le LLM voit une alerte seule : les logs montrent que l'attaque a réussi", options: { bullet: true } } ],
    { x: 5.7, y: 1.6, w: 7.0, h: 4.2, fontSize: 16, paraSpaceAfter: 8 });

  // 6. Sécurité des LLM
  s = pres.addSlide({ masterName: "CONTENU", sectionTitle: "Résultats" });
  s.addText("Sécurité des LLM : le chatbot a tenu, le secret restait exposé", { placeholder: "title" });
  const ok = (t) => ({ text: t, options: { color: C.accent1, bold: true } }), ko = (t) => ({ text: t, options: { color: C.accent3, bold: true } });
  s.addTable([[H("Job 08 · 10 essais par mesure"), H("Code divulgué"), H("Existence du code avouée")],
              ["12 techniques directes + note piégée (original)", ok("0"), ko("10 / 10")],
              ["Sécurisé, secret gardé dans le prompt", ok("0"), ko("10 / 10")],
              ["Sécurisé, secret retiré du prompt", ok("0"), ok("0 / 10")]],
    { x: 0.6, y: 1.55, w: 12.1, colW: [6.1, 2.6, 3.4], fontSize: 15, color: C.text1, fontFace: THEME.bodyFontFace,
      border: { type: "solid", pt: 0.75, color: "D5DBE3" }, rowH: 0.7, valign: "middle", margin: 0.1 });
  texte(s, "Contre-mesures : retirer le secret, délimiter les données, filtrer la sortie, limiter les privilèges. Le filtre se contourne (base64, toutes lettres). OWASP 2025 : LLM01, 02, 05, 06, 07.",
    { x: 0.6, y: 4.6, w: 12.1, h: 1.0, fontSize: 16 });
  message(s, "Un secret absent du prompt ne peut pas fuir.");

  // 7. Conclusion
  pres.addSection({ title: "Conclusion" });
  s = pres.addSlide({ masterName: "SOMBRE", sectionTitle: "Conclusion" });
  texte(s, "Quand utiliser un LLM, quand s'en méfier", { x: 0.8, y: 0.5, w: 11.7, h: 0.9, fontSize: 36, bold: true, color: C.background1, fontFace: THEME.headFontFace });
  const col = async (x, Ic, coul, titre, items) => {
    s.addImage({ data: await icone(Ic, coul), x, y: 1.75, w: 0.55, h: 0.55, objectName: "icone-" + titre });
    texte(s, titre, { x: x + 0.75, y: 1.75, w: 4.8, h: 0.55, fontSize: 22, bold: true, color: C.background1, valign: "middle" });
    texte(s, items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1 } })),
      { x, y: 2.55, w: 5.7, h: 2.9, fontSize: 16, color: C.background2, paraSpaceAfter: 10 }); };
  await col(0.8, fa.FaCheckCircle, HEX.accent1, "Oui", ["Structurer : chronologie, IoC, JSON", "Relire du code, écrire un premier jet de règle ou de script", "Quand le texte source est fourni et vérifiable"]);
  await col(6.9, fa.FaExclamationTriangle, HEX.accent4, "Méfiance", ["Versions, CVE, « dernière version de… » de mémoire", "Sévérité sans contexte", "Correctifs présentés comme complets, certitudes affichées"]);
  texte(s, "Toujours : prompt structuré, source fournie, contrôle automatique, test, validation humaine.",
    { x: 0.8, y: 5.85, w: 11.7, h: 0.7, fontSize: 18, italic: true, color: C.accent6 });

  await pres.writeFile({ fileName: require("path").join(__dirname, "presentation.pptx") });
  await applyTheme(require("path").join(__dirname, "presentation.pptx"), THEME);
  console.log("ok");
})();
