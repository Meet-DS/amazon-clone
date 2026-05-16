# shop/templatetags/math_filters.py
from django import template
from decimal import Decimal

register = template.Library()

@register.filter
def mul(value, arg):
    """
    Multiply two numbers for template use.
    Works with Decimal, int, float or numeric strings.
    """
    try:
        # Use Decimal for money to avoid float rounding issues
        v = Decimal(str(value))
        a = Decimal(str(arg))
        return v * a
    except Exception:
        try:
            return float(value) * float(arg)
        except Exception:
            return ''
