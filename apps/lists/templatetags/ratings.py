from django import template
from django.utils.html import format_html

register = template.Library()


@register.filter
def stars(rating: int) -> str:
    """Five stars drawn by app.css, 4 of them lit, which screen readers announce as "4 out of 5"."""
    return format_html(
        '<span class="stars" role="img" aria-label="{} out of 5" style="--rating: {}"></span>',
        rating,
        rating,
    )
