"""
FilterSet for Title model to enable filtering by category, genre, name,
and year.
"""

import django_filters

from titles.models import Title


class TitleFilter(django_filters.FilterSet):
    """
    FilterSet for Title model to enable filtering by category, genre, name,
    and year.
    """
    category = django_filters.CharFilter(field_name='category__slug')
    genre = django_filters.CharFilter(field_name='genre__slug')

    class Meta:
        model = Title
        fields = ('category', 'genre', 'name', 'year')
