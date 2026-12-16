# structure / a_xss

## Prompt

```text
Rôle : tu es formateur en sécurité applicative web.
Public : développeurs web juniors (connaissent HTML/JS et les formulaires, pas la sécurité).
Contexte : formation interne d'une PME qui édite une boutique en ligne en Python/Flask.
Tâche : explique ce qu'est une faille XSS stockée (persistante).
Format de sortie, en Markdown, dans cet ordre :
1. Définition en 2 phrases.
2. Scénario d'attaque concret en 4 étapes numérotées (sur un champ « avis client »).
3. Différence avec le XSS réfléchi, en 2 phrases.
4. Exemple de code Flask vulnérable (5 lignes max) puis la version corrigée.
5. 3 mesures de prévention, classées de la plus à la moins efficace.
Contraintes : 300 mots maximum hors code ; pas de charge malveillante réelle qui vole des cookies (utilise alert(1)) ; cite la catégorie OWASP Top 10 correspondante et le CWE.
```

## Réponse brute du LLM (9 s, 356 mots)

# XSS stockée (persistante)

## 1. Définition
Une faille XSS stockée survient quand une application enregistre une donnée saisie par un utilisateur (base de données, fichier) puis la réaffiche plus tard dans une page sans l'échapper. Le script injecté s'exécute alors dans le navigateur de **chaque visiteur** qui consulte cette page.

**Classification :** OWASP Top 10 2021 – **A03 : Injection** ; **CWE-79**.

## 2. Scénario d'attaque (champ « avis client »)
1. L'attaquant poste un avis contenant `<script>alert(1)</script>` sur la fiche d'un produit.
2. Le serveur enregistre l'avis tel quel en base de données.
3. Un client (ou un administrateur) ouvre la fiche produit : Flask insère l'avis brut dans le HTML.
4. Le navigateur de la victime exécute le script (ici une simple `alert(1)`) : l'attaquant a pu injecter du code dans notre site, sans que la victime ne fasse rien de particulier.

## 3. Différence avec le XSS réfléchi
Le XSS réfléchi n'est pas enregistré : la charge est contenue dans la requête (ex. un lien piégé) et renvoyée immédiatement dans la réponse. Le XSS stocké est plus dangereux, car il touche toutes les personnes qui consultent la page, sans qu'elles aient à cliquer sur un lien piégé.

## 4. Code Flask

**Vulnérable :**
```python
@app.route("/produit/<int:id>")
def produit(id):
    avis = db.get_reviews(id)  # texte brut saisi par les clients
    html = "".join(f"<p>{a.texte}</p>" for a in avis)
    return render_template_string("<h1>Avis</h1>" + html)
```

**Corrigé :**
```python
@app.route("/produit/<int:id>")
def produit(id):
    avis = db.get_reviews(id)
    return render_template("produit.html", avis=avis)
# produit.html : {% for a in avis %}<p>{{ a.texte }}</p>{% endfor %}
```
Jinja2 échappe automatiquement `{{ ... }}` : `<script>` s'affiche comme du texte.

## 5. Prévention (de la plus à la moins efficace)
1. **Échapper systématiquement à l'affichage** (auto-escaping Jinja2 activé, ne jamais utiliser `|safe` ni `Markup` sur des données utilisateur, ne pas construire du HTML par concaténation).
2. **Content-Security-Policy stricte** (ex. `script-src 'self'`, sans `unsafe-inline`) : seconde ligne de défense qui bloque l'exécution des scripts injectés.
3. **Valider les entrées côté serveur** (longueur, format) et, si du HTML est vraiment nécessaire, l'assainir avec une bibliothèque dédiée comme `bleach` ; cela complète l'échappement mais ne le remplace jamais.
