"""Partie B : une configuration par environnement.

Chaque configuration est lancée dans un processus à part, comme le ferait un serveur.
"""

import os
import subprocess
import sys
from pathlib import Path

from django.conf import settings

RACINE = Path(__file__).resolve().parent.parent
PRODUCTION = {
    "DJANGO_SETTINGS_MODULE": "config.settings.prod",
    "DJANGO_SECRET_KEY": "une-cle-de-production-assez-longue-pour-le-test",
    "DJANGO_ALLOWED_HOSTS": "campus.example.com,www.campus.example.com",
}


def lancer(*args, **variables):
    env = {k: v for k, v in os.environ.items() if k != "DJANGO_SETTINGS_MODULE"}
    return subprocess.run(
        [sys.executable, "manage.py", *args],
        cwd=RACINE,
        env=env | variables,
        capture_output=True,
        text=True,
    )


def reglage(nom, **variables):
    code = f"from django.conf import settings; print(settings.{nom})"
    resultat = lancer("shell", "--no-imports", "-c", code, **variables)
    return resultat.stdout.strip()


def test_pytest_utilise_la_configuration_de_test():
    assert settings.SETTINGS_MODULE == "config.settings.test"
    assert "memory" in settings.DATABASES["default"]["NAME"]  # SQLite en mémoire
    assert settings.PASSWORD_HASHERS == [
        "django.contrib.auth.hashers.MD5PasswordHasher"
    ]


def test_manage_py_part_en_developpement():
    assert reglage("SETTINGS_MODULE") == "config.settings.dev"
    assert reglage("DEBUG") == "True"


def test_la_production_refuse_de_partir_sans_sa_cle():
    resultat = lancer("check", DJANGO_SETTINGS_MODULE="config.settings.prod")
    assert resultat.returncode != 0
    assert "DJANGO_SECRET_KEY" in resultat.stderr


def test_la_production_lit_l_environnement():
    assert reglage("DEBUG", **PRODUCTION) == "False"
    assert reglage("SECRET_KEY", **PRODUCTION) == PRODUCTION["DJANGO_SECRET_KEY"]
    attendu = "['campus.example.com', 'www.campus.example.com']"
    assert reglage("ALLOWED_HOSTS", **PRODUCTION) == attendu


def test_le_fichier_journal_ne_sert_qu_en_production():
    assert "fichier" not in settings.LOGGING["handlers"]
    nom = "LOGGING['loggers']['reservations']['handlers']"
    assert reglage(nom, **PRODUCTION) == "['console', 'fichier']"
