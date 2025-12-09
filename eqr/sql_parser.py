# eqr/sql_parser.py

import sqlglot
from sqlglot import parse_one
from sqlglot.expressions import (
    Table, From, Join, Where, Group, And, Condition
)


# ---------------------------------------------------------
# 1. Parse SQL Safely
# ---------------------------------------------------------
def parse_sql(query: str):
    try:
        return parse_one(query)
    except Exception:
        return None


# ---------------------------------------------------------
# 2. Canonicalize Table Aliases
# ---------------------------------------------------------
def canonicalize_aliases(ast):
    alias_map = {}
    counter = 1

    for table in ast.find_all(Table):
        alias = table.alias
        name = table.name

        key = alias or name

        if key not in alias_map:
            alias_map[key] = f"T{counter}"
            counter += 1

        table.set("alias", alias_map[key])

    return ast


# ---------------------------------------------------------
# 3. Canonicalize Join Order (SAFE METHOD)
# ---------------------------------------------------------
def sort_joins(ast):
    """
    Extract all tables in query → sort alphabetically → rebuild FROM.
    This avoids direct manipulation of Join nodes.
    """

    table_nodes = list(ast.find_all(Table))
    table_names = sorted({t.name for t in table_nodes})

    if len(table_names) <= 1:
        return ast

    # Rebuild FROM with sorted JOIN ORDER
    base = table_names[0]
    join_sql = f"FROM {base}"

    for t in table_names[1:]:
        join_sql += f" JOIN {t} ON 1=1"

    new_from = sqlglot.parse_one(join_sql).find(From)

    old_from = ast.find(From)
    if old_from and new_from:
        old_from.replace(new_from)

    return ast


# ---------------------------------------------------------
# 4. Canonicalize AND predicate order
# ---------------------------------------------------------
def sort_predicates(ast):
    where = ast.find(Where)
    if not where or not where.this:
        return ast

    condition = where.this

    # If not AND, nothing to sort
    if condition.key != "and":
        return ast

    # Extract AND parts
    parts = []
    for c in condition.flatten():
        parts.append(c)

    parts_sorted = sorted(parts, key=lambda p: p.sql())

    # Rebuild canonical AND tree
    new_cond = parts_sorted[0]
    for p in parts_sorted[1:]:
        new_cond = And(this=new_cond, expression=p)

    where.set("this", new_cond)
    return ast


# ---------------------------------------------------------
# 5. Main Canonicalizer
# ---------------------------------------------------------
def canonicalize_query(query: str):
    ast = parse_sql(query)
    if ast is None:
        return None, None

    ast = canonicalize_aliases(ast)
    ast = sort_joins(ast)
    ast = sort_predicates(ast)

    return ast.sql(), ast


# ---------------------------------------------------------
# EXTRACTION FUNCTIONS FOR WORKLOAD MINING
# ---------------------------------------------------------

# 6. Extract WHERE predicates
def extract_predicates(ast):
    preds = []
    where = ast.find(Where)

    if not where or not where.this:
        return preds

    # If AND chain, gather all parts
    if where.this.key == "and":
        for cond in where.this.flatten():
            preds.append(cond.sql())
    else:
        preds.append(where.this.sql())

    return preds


# 7. Extract join pattern summary
def extract_joins(ast):
    tables = [t.name for t in ast.find_all(Table)]
    if not tables:
        return []
    return ["->".join(sorted(set(tables)))]


# 8. Extract GROUP BY attributes
def extract_groupby(ast):
    groups = []
    gnode = ast.find(Group)
    if not gnode:
        return groups

    if not gnode.expressions:
        return groups

    for expr in gnode.expressions:
        groups.append(expr.sql())

    return groups
