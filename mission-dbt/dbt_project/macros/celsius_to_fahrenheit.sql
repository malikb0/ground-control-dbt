{# A macro is a reusable function, written in Jinja, that expands into SQL. #}
{# Express the rule once; every model that calls it follows. #}
{% macro celsius_to_fahrenheit(celsius_col) %}
    ({{ celsius_col }} * 9.0 / 5.0 + 32.0)
{% endmacro %}