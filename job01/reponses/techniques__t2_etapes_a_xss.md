# techniques / t2_etapes_a_xss

## Prompt

```text
Tu es formateur en sécurité applicative pour des développeurs juniors.
Explique la faille XSS stockée en raisonnant étape par étape : d'abord le chemin de la donnée (saisie, stockage, affichage), puis à quelle étape exacte la faille apparaît, puis où placer chaque défense et pourquoi à cet endroit.
Numérote chaque étape de ton raisonnement. 300 mots maximum. Utilise alert(1) comme seule charge d'exemple.
```

## Réponse brute du LLM (9 s, 321 mots)

# XSS stockée : raisonnement étape par étape

**Partie 1 : le chemin de la donnée**

1. **Saisie** : un utilisateur remplit un champ (commentaire, pseudo). Un attaquant y écrit `<script>alert(1)</script>`.
2. **Transport** : le serveur reçoit la chaîne comme n'importe quel texte. Rien d'anormal à ce stade.
3. **Stockage** : la chaîne est enregistrée telle quelle en base. Elle est inerte, une base ne l'exécute pas.
4. **Récupération** : plus tard, l'application relit la valeur pour construire une page.
5. **Affichage** : la valeur est insérée dans le HTML envoyé au navigateur d'une autre personne.

**Partie 2 : où apparaît la faille**

6. Ni la saisie, ni le stockage ne sont la faille : ce sont des étapes normales.
7. La faille apparaît à l'**étape 5** : le texte est inséré comme du HTML au lieu d'être traité comme du texte. Le navigateur de la victime interprète la balise et exécute `alert(1)`.
8. Le mot « stockée » signifie que la charge persiste et touche chaque visiteur, sans qu'il clique sur un lien piégé.

**Partie 3 : où placer les défenses**

9. **Encodage à la sortie (défense principale, étape 5)** : transformer `<` en `&lt;` selon le contexte (HTML, attribut, JavaScript, URL). C'est ici que la donnée devient dangereuse, donc c'est ici qu'on la neutralise. Les moteurs de templates modernes le font par défaut ; évitez `innerHTML` et `|safe`.
10. **Validation à la saisie (étape 1)** : limiter longueur, format, caractères attendus (un âge = un nombre). Cela réduit la surface d'attaque mais ne suffit pas, car un commentaire doit pouvoir contenir `<`.
11. **Politique CSP (étape 5, côté navigateur)** : un en-tête qui interdit les scripts inline. C'est un filet de sécurité si l'encodage est oublié quelque part.
12. **Cookies `HttpOnly`** : limitent les dégâts (vol de session) si une faille subsiste.

**À retenir** : on stocke la donnée brute, on l'encode **au moment de l'affichage**, selon le contexte.
