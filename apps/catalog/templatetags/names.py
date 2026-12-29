from django import template

register = template.Library()


@register.filter
def longest_word(name: str) -> int:
    """How many letters the longest word has, so app.css can size a tile's text to fit it."""
    return max(len(word) for word in name.split())
