# TP 4 · Réponses

Binôme : Nayir / Abdou

## Question 1

Une méthode du modèle convient si la durée est une règle métier, utilisée aussi en Python (services, API, administration). Un filtre convient si elle ne sert qu'à l'affichage dans les templates. Ici, elle n'est affichée que dans une page : le filtre suffit. Si on ajoutait une durée maximale de réservation, il faudrait en faire une méthode.

## Question 2

Le context processor s'exécute à chaque page. Avec un dictionnaire vide, on évite une requête SQL inutile pour les étudiants. De plus, `0` serait faux : il voudrait dire « aucune demande en attente », alors que l'étudiant n'a simplement pas accès à cette information.

## Question 3

Avec `os.environ[...]`, le site refuse de démarrer si la clé manque : on voit l'oubli tout de suite. Avec `get` et une valeur par défaut, il démarrerait avec une clé écrite dans le code, donc connue de tous ceux qui ont accès au dépôt. On pourrait alors falsifier des sessions.

## Question 4

En développement, on lit les traces directement dans la console. Pendant les tests, un fichier se remplirait de fausses traces. En production, personne ne regarde la console : il faut garder les traces pour comprendre un problème après coup.

## Question 5

Les réglages sont lus une seule fois, au démarrage, avant que Django soit prêt à traduire et sans connaître la langue du visiteur. `gettext` traduirait tout de suite. `gettext_lazy` attend l'affichage, et traduit donc dans la langue de la requête.

## Question 6

Le texte « Réserver » n'est pas dans `django.po` : sans traduction, Django affiche le texte d'origine. Il faut ajouter `msgid "Réserver"` et `msgstr "Book"` dans le fichier, le recompiler avec `pybabel compile`, puis relancer le serveur. Il faut aussi `{% load i18n %}` dans `materiel.html`, car un template enfant n'hérite pas des `load` de son parent.

## Avertissements de `check --deploy`

Il manque surtout le HTTPS : redirection (`SECURE_SSL_REDIRECT`), HSTS (`SECURE_HSTS_SECONDS`) et cookies sécurisés (`SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`). La clé d'essai est aussi trop courte : il faut au moins 50 caractères aléatoires.
