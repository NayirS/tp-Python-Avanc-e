import os

from .base import *  # noqa: F403
from .base import BASE_DIR, LOGGING

DEBUG = False
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
ALLOWED_HOSTS = os.environ["DJANGO_ALLOWED_HOSTS"].split(",")

DOSSIER_LOGS = BASE_DIR / "logs"
DOSSIER_LOGS.mkdir(exist_ok=True)

LOGGING["handlers"]["fichier"] = {
    "class": "logging.handlers.RotatingFileHandler",
    "filename": DOSSIER_LOGS / "campus.log",
    "maxBytes": 1_000_000,
    "backupCount": 5,
    "encoding": "utf-8",
    "filters": ["identifiant"],
    "formatter": "detaille",
}
LOGGING["loggers"]["reservations"]["handlers"].append("fichier")
