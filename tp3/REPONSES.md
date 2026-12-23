# TP 3 · Réponses

Binôme : Nayir / Abdou

## Question 1

"IdentifiantRequeteMiddleware" est en premier. "TempsReponseMiddleware" s'exécute alors à l'intérieur pendant que l'identifiant est connu. Dans l'ordre inverse, la trace « Requête lente » est écrite après la remise à zéro de la "ContextVar" .

## Question 2

Il s'applique à toutes les pages sans toucher aux vues, y compris les 404 et l'administration, et il compte aussi le temps des autres middlewares placés après lui. Un décorateur reste meilleur quand la règle ne concerne que quelques vues, par exemple `@login_required` ou `@require_POST`.

## Question 3

Je cherche le numéro dans `logs/campus.log`. Comme il est écrit sur chaque ligne de nos traces, je retrouve direct ce qui s'est passé pendant sa requête à lui, sans me perdre dans celles des autres.

## Question 4

En dernier, donc après `AuthenticationMiddleware`, parce qu'il a besoin de `request.user`. Si on le met en premier, `request.user` n'existe pas encore, du coup en maintenance ça plante : erreur 500 au lieu de la 503.

## Question 5

Sinon l'équipe ne peut plus se connecter. Un gestionnaire déconnecté serait bloqué comme tout le monde, vu que le site ne peut pas savoir qu'il est `is_staff`.

## Question 6

On a écrit juste deux méthodes : `get_queryset` pour garder que les matériels de la catégorie (ou faire une 404), et `get_titre` pour afficher son nom. Tout le reste vient de `CatalogueView` : le template, les 12 par page, la recherche et le contexte.

## Question 7

`paginate_by = 12`. On n'a rien écrit pour la 404 : c'est `ListView` qui la fait toute seule quand la page n'existe pas.

## Question 8

Parce que l'utilisateur pourrait tricher : réserver au nom de quelqu'un d'autre ou valider sa propre demande. L'emprunteur, on le prend avec `request.user`, et le statut est « en attente » par défaut dans le modèle.

## Question 9

Il vient du modèle : c'est la contrainte `reservation_fin_apres_debut`, avec son message `violation_error_message`. Le `ModelForm` vérifie aussi les contraintes du modèle quand on appelle `is_valid()`.

## Question 10

Sinon, si la personne actualise la page, le formulaire repart et ça refait une demande. Avec la redirection, actualiser recharge juste la page « Mes réservations ».

## Question 11

Cacher le bouton, ça ne protège pas. N'importe qui peut envoyer un POST à `/reservations/12/annuler/` en changeant le numéro. Il faut donc vérifier dans la vue que la réservation est bien à lui.

## Question 12

Un GET ne doit rien modifier. Sinon, un simple clic sur un lien piégé, ou même une image dans une page, peut annuler ta réservation sans que tu le saches. En plus, Django ne vérifie pas le jeton CSRF sur un GET.
