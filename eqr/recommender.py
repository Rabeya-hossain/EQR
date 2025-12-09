# eqr/recommender.py

import sqlglot
from sqlglot.expressions import Where, Group, Table, And, Join
from eqr.sql_parser import canonicalize_query


class RecommendationEngine:
    def __init__(self, alpha=0.6):
        """
        alpha = weight for workload evidence.
        (1-alpha) = weight for LLM semantic alignment.
        """
        self.alpha = alpha

    # ===================================================================
    # MAIN API
    # ===================================================================
    def recommend(self, query, workload_summary, llm_insights):
        """
        Returns ranked recommendations:
        [
         { "recommendation": sql, "type": "...", "score": x, "evidence": "..."},
         ...
        ]
        """
        canonical_sql, ast = canonicalize_query(query)

        if ast is None:
            return []

        candidates = []
        candidates += self._recommend_filters(ast, workload_summary)
        candidates += self._recommend_groupby(ast, workload_summary)
        candidates += self._recommend_joins(ast, workload_summary)

        # Score candidates
        ranked = []
        for c in candidates:
            score = self._score_candidate(c, llm_insights)
            ranked.append({
                "recommendation": c["sql"],
                "type": c["type"],
                "score": round(score, 4),
                "evidence": c["evidence"]
            })

        ranked.sort(key=lambda x: x["score"], reverse=True)
        return ranked

    # ===================================================================
    # FILTER RECOMMENDATIONS
    # ===================================================================
    def _recommend_filters(self, ast, summary):
        frequent_filters = summary["frequent_filters"]
        candidates = []

        for f, freq in frequent_filters:
            new_sql = self._inject_filter(ast, f)
            if new_sql:
                candidates.append({
                    "type": "filter",
                    "sql": new_sql,
                    "support": freq,
                    "evidence": f"Filter '{f}' appears {freq} times in workload"
                })

        return candidates

    def _inject_filter(self, ast, filter_expr):
        """
        Inject WHERE <filter_expr> into query.
        Example filter_expr: "a.Name = 'Taylor'"
        """
        try:
            new_ast = ast.copy()

            where_node = new_ast.find(Where)

            # CASE 1 — No WHERE clause exists → add one
            if not where_node:
                where_ast = sqlglot.parse_one(f"WHERE {filter_expr}").find(Where)
                new_ast.append("where", where_ast)
                return new_ast.sql()

            # CASE 2 — Already has WHERE → append with AND
            existing = where_node.this
            new_condition = sqlglot.parse_one(filter_expr)

            # canonical AND append
            combined = And(this=existing, expression=new_condition)
            where_node.set("this", combined)

            return new_ast.sql()

        except Exception:
            return None

    # ===================================================================
    # GROUP-BY RECOMMENDATIONS
    # ===================================================================
    def _recommend_groupby(self, ast, summary):
        frequent_groups = summary["frequent_groupby"]
        candidates = []

        for g, freq in frequent_groups:
            new_sql = self._inject_groupby(ast, g)
            if new_sql:
                candidates.append({
                    "type": "groupby",
                    "sql": new_sql,
                    "support": freq,
                    "evidence": f"Group-by '{g}' appears {freq} times"
                })

        return candidates

    def _inject_groupby(self, ast, group_expr):
        """
        Inject GROUP BY <group_expr>
        Example: group_expr = "a.Name"
        """
        try:
            new_ast = ast.copy()

            group_node = new_ast.find(Group)
            parsed_group = sqlglot.parse_one(group_expr)

            # CASE 1 — Append to existing GROUP BY
            if group_node:
                group_node.append("expressions", parsed_group)
                return new_ast.sql()

            # CASE 2 — Create new GROUP BY
            new_group = sqlglot.exp.Group(expressions=[parsed_group])
            new_ast.append("group", new_group)

            return new_ast.sql()

        except Exception:
            return None

    # ===================================================================
    # JOIN RECOMMENDATIONS
    # ===================================================================
    def _recommend_joins(self, ast, summary):
        frequent_joins = summary["frequent_joins"]
        candidates = []

        for join_pattern, freq in frequent_joins:
            tables = join_pattern.split("->")

            new_queries = self._make_join_suggestions(ast, tables)
            for sql_q in new_queries:
                candidates.append({
                    "type": "join",
                    "sql": sql_q,
                    "support": freq,
                    "evidence": f"Join pattern {join_pattern} appears {freq} times"
                })

        return candidates

    def _make_join_suggestions(self, ast, tables):
        """
        Suggest exploring related tables by adding missing joins.
        """
        suggestions = []
        existing_tables = {t.name for t in ast.find_all(Table)}

        for t in tables:
            if t not in existing_tables:
                try:
                    new_ast = ast.copy()
                    join_node = sqlglot.parse_one(f"JOIN {t} ON 1=1").find(Join)

                    # Append join to FROM clause
                    from_node = new_ast.find(sqlglot.expressions.From)
                    if from_node:
                        from_node.append("expressions", join_node)
                        suggestions.append(new_ast.sql())

                except Exception:
                    pass

        return suggestions

    # ===================================================================
    # SCORING
    # ===================================================================
    def _score_candidate(self, candidate, llm_insights):
        """
        Score = alpha * workload_support + (1-alpha) * semantic_alignment
        """
        support = candidate["support"]

        # With dummy LLM, narrative always exists
        narrative = llm_insights["narrative"].lower() if llm_insights else ""

        semantic_score = 0
        for token in candidate["sql"].lower().split():
            if token in narrative:
                semantic_score += 1

        return self.alpha * support + (1 - self.alpha) * semantic_score
