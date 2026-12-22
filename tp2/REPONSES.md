# TP 2 · Réponses

Binôme : Nayir / Abdou

## Question 1

Sans `makemigrations`, aucune migration n'est créée : la base garde son ancienne structure. Si l'on oublie seulement `migrate`, le fichier de migration existe mais n'est pas appliqué. Dans les deux cas, le code et la base ne correspondent plus, et une requête sur le nouveau champ échoue (`no such column`).

## Question 2

Avec `CASCADE`, supprimer une catégorie aurait supprimé tous ses matériels. `PROTECT` lève une `ProtectedError` à la place.

## Question 3

Seulement `api_liste` et `api_detail`, pour remplacer `asdict` par `en_dict()`. Les autres vues passent par les fonctions de `catalogue.py`, qui ont gardé leur nom et leurs paramètres : elles ne savent pas d'où viennent les données.

## Question 4

10 requêtes : 1 pour la liste des matériels, puis 1 par matériel pour lire sa catégorie (9). C'est le problème « N+1 ». `select_related` fait une jointure et récupère tout en une seule requête.

## Question 5

Quand on parcourt le résultat, pas à l'appel de `filtrer()`. Un QuerySet est paresseux : la requête part dans la boucle `{% for %}` du template, ou dans la liste construite par `api_liste`.

## Question 6

La vue n'est pas le seul moyen d'écrire dans la base : il y a aussi l'administration, la console, les commandes et les autres vues. La contrainte s'applique dans tous les cas.

## Question 7

Une `CheckConstraint` ne vérifie qu'une ligne à la fois. Pour détecter un chevauchement, il faut comparer la ligne avec les autres réservations du même matériel.

## Question 8

Non. Elle est faite pour le personnel qui gère le matériel. Un étudiant y verrait et pourrait modifier les données des autres, et l'administration ne passe pas par `reserver()`, donc ne vérifie pas la disponibilité.

## Question 9

Un refus est un cas prévu : l'application fonctionne normalement. `WARNING` signale un fait à surveiller, par exemple un matériel trop demandé. `ERROR` est réservé à une vraie panne, qui demande une correction.

## Question 10

Les deux demandes pourraient vérifier la disponibilité avant que l'une des deux soit enregistrée. Chacune verrait la caméra libre, et elle serait réservée deux fois. Avec le verrou, la deuxième attend la fin de la première, puis est refusée. SQLite ignore `select_for_update` : ce verrou agit avec une base comme PostgreSQL.

## Question 11

Un mot de passe et un jeton de session (ou une clé d'API).
