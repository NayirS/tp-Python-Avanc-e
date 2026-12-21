class ReferenceConverter:
    """Trois lettres majuscules, un tiret, quatre chiffres : ORD-0001."""

    regex = "[A-Z]{3}-[0-9]{4}"

    def to_python(self, value):
        return value

    def to_url(self, value):
        return value
