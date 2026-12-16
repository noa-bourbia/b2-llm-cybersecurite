# Obtenir et configurer une clé d'API Gemini gratuite

À faire **avant le Job 07**. Compte à prévoir : un compte Google personnel.

## 1. Créer la clé
1. Ouvrez Google AI Studio (https://aistudio.google.com) et connectez-vous avec votre compte Google.
2. Cherchez la section de gestion des clés d'API (« Get API key » / « Obtenir une clé API »).
3. Créez une clé. Si on vous demande de choisir un projet, laissez un projet par défaut ou créez-en un nouveau.
4. Copiez la clé. Traitez-la comme un mot de passe.

L'interface de Google évolue : si les intitulés diffèrent, appuyez-vous sur la documentation officielle (https://ai.google.dev/gemini-api/docs).

## 2. Configurer le projet
1. Dans votre dépôt, copiez `.env.example` en `.env`.
2. Collez votre clé dans `LLM_API_KEY`.
3. Vérifiez que `.env` figure dans votre `.gitignore` **avant** le premier commit : `git check-ignore -v .env` doit afficher une ligne.
4. Installez la dépendance : `pip install requests`.

## 3. Choisir le modèle et tester
```
python llm_client.py modeles    # liste les modèles accessibles avec votre clé
```
Choisissez un modèle de la famille « flash » (les modèles « pro » ne sont en général pas gratuits) et écrivez son nom dans `LLM_MODEL`. Puis :
```
python llm_client.py test       # doit afficher : OK
```

**Toute la classe utilise le même modèle** pour les Jobs 07 et 08 (l'enseignant l'indique).

## 4. Quotas et erreurs
- L'offre gratuite impose un nombre limité de requêtes par minute et par jour. Une erreur HTTP 429 (« RESOURCE_EXHAUSTED ») signifie que la limite est atteinte : le client réessaie seul quelques fois, mais évitez de lancer des boucles inutiles.
- Testez d'abord sur 1 ou 2 alertes avant de traiter tout le lot.
- Les limites sont par projet, pas par poste : plusieurs clés d'un même projet partagent le même quota.

## 5. Confidentialité et sécurité
- Sur l'offre gratuite, ce que vous envoyez peut être utilisé par Google pour améliorer ses produits. **N'envoyez que les données fictives du TP.**
- Si une clé fuit (poussée sur GitHub par erreur, affichée en cours...), **supprimez-la immédiatement** dans Google AI Studio et recréez-en une. Supprimer le fichier d'un commit ne suffit pas : la clé reste dans l'historique Git.
- À la fin du TP, supprimez votre clé.
