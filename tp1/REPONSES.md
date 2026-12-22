# TP 1 · Réponses

Binôme : Nayir / Abdou

## Question 1

Le projet `config` contient les réglages et les routes principales du site. L'application `reservations` contient une fonctionnalité ses vues et  ses routes, ses templates. Un projet regroupe plusieur applications, et une application peut servir dans plusieurs projets.

## Question 2

`/etat/` fonctionne encore : la route importe directement la vue, qui n'utilise pas de template. Par contre, `/` et les fiches donnent une erreur 500 (`TemplateDoesNotExist`), car Django ne cherche les dossiers `templates/` que dans les applications installées.

## Question 3

On ne peut pas oublier le cas d'erreur sans s'en rendre compte. Avec `None`, l'erreur arriverait plus loin (`'NoneType' object has no attribute 'nom'`) et serait plus dure à comprendre. Ici, l'appelant reçoit toujours un vrai `Materiel` et traite l'absence avec un `except` s'il le souhaite.

## Question 4

Elle oblige à nommer les arguments : `filtrer(texte="sony")` marche, `filtrer("sony")` lève une `TypeError`. L'appel est plus lisible et on ne peut pas inverser les deux chaînes.

## Question 5

L'adresse n'est écrite qu'à un seul endroit, dans `urls.py`. Si elle change, tous les liens suivent. De plus, une route inconnue ou une référence mal formée provoque une erreur tout de suite, au lieu d'un lien cassé.

## Question 6

Le chemin identifie une ressource : sans la référence, la page n'a pas de sens. La chaîne de requête sert aux options facultatives (recherche, tri, filtre) : sans `?q=`, la page `/` fonctionne quand même.

## Question 7

`chercher` est du Python pur, elle ne connaît ni Django ni HTTP. On peut donc la réutiliser , C'est la vue qui choisit la réponse : une page 404 pour le site

## Question 8

- `/materiels/ord-0001/` : le routeur de Django. Le convertisseur n'accepte pas la références , aucune route ne correspond et la vue n'est pas appelée.
- `/materiels/ZZZ-9999/` : la vue `fiche`. Le format est bon, mais chercher lève `MaterielIntrouvable`, que la vue transforme en `Http404`.

## Question 9

`/etat/` est capté par la nouvelle route, avec `page="etat"`, et la vue `etat` n'est plus jamais appelée. Django parcourt les routes dans l'ordre et s'arrête à la première qui correspond. Il faut donc mettre les routes générales à la fin.

## Question 10

L'application mobile attend du JSON : une page HTML ferait échouer sa lecture de la réponse. Elle peut ainsi se fier au statut 404 et afficher le message d'erreur.
