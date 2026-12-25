from django import template
from django.utils.html import format_html

register = template.Library()


@register.filter
def stars(rating: int) -> str:
    """4 -> ★★★★☆, which screen readers announce as "4 out of 5"."""
    return format_html(
        '<span class="stars" role="img" aria-label="{} out of 5">{}</span>',
        rating,
        "★" * rating + "☆" * (5 - rating),
    )
