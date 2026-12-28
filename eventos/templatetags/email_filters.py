from django import template
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter(name='email_off')
def email_off(value):
    if not value or not str(value).strip():
        return value
    return mark_safe(f"<!--email_off-->{value}<!--/email_off-->")
