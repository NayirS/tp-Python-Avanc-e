"""Partie C : le site en anglais."""

from django.conf import settings


def test_les_langues_proposees():
    assert [code for code, nom in settings.LANGUAGES] == ["fr", "en"]
    assert settings.LANGUAGE_CODE == "fr"


def test_le_middleware_est_a_sa_place():
    ordre = settings.MIDDLEWARE
    locale = ordre.index("django.middleware.locale.LocaleMiddleware")
    assert ordre.index("django.contrib.sessions.middleware.SessionMiddleware") < locale
    assert locale < ordre.index("django.middleware.common.CommonMiddleware")


def test_le_francais_par_defaut(client, catalogue):
    page = client.get("/").text
    assert '<html lang="fr">' in page
    assert ">Connexion</a>" in page


def test_un_navigateur_anglais(client, catalogue):
    page = client.get("/", HTTP_ACCEPT_LANGUAGE="en").text
    assert '<html lang="en">' in page
    assert ">Log in</a>" in page
    assert "<title>Catalogue · Campus</title>" in page


def test_le_menu_d_un_etudiant_en_anglais(client, catalogue, alice):
    client.force_login(alice)
    page = client.get("/", HTTP_ACCEPT_LANGUAGE="en").text
    assert ">My bookings</a>" in page
    assert ">Log out</button>" in page


def test_le_menu_d_un_gestionnaire_en_anglais(client, reservation, gestionnaire):
    client.force_login(gestionnaire)
    assert "Requests (1)" in client.get("/", HTTP_ACCEPT_LANGUAGE="en").text


def test_le_visiteur_choisit_sa_langue(client, catalogue):
    page = client.get("/").text
    assert 'name="language" value="en"' in page
    client.post("/i18n/setlang/", {"language": "en", "next": "/"})
    assert ">Log in</a>" in client.get("/", HTTP_ACCEPT_LANGUAGE="fr").text
