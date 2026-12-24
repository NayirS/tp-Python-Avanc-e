from .dev import *  # noqa: F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "campus",
        "USER": "campus",
        "PASSWORD": "campus",
        "HOST": "localhost",
        "PORT": "5433",
    }
}
