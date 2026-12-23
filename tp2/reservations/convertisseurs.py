class ReferenceConverter:
    """Référence de matériel dans une URL : trois majuscules, un tiret, 4 chiffres."""

    regex = r"[A-Z]{3}-[0-9]{4}"

    def to_python(self, value):
        return value

    def to_url(self, value):
        return value
