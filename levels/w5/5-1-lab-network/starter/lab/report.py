"""build_report(rows): rows are [name, value, limit] texts.

Return a list of lines: "WARN name value" for each warning, in order,
then "EXCESS n" (total of value - limit over the warnings) and
"SKIPPED n" (rows where value or limit is not a number).
Values and the excess have 1 decimal.
"""
