# eqr/explainer.py

import sqlglot
from eqr.sql_parser import canonicalize_query, extract_predicates, extract_groupby, extract_joins


class ExplanationEngine:
    def __init__(self):
        pass

    # ---------------------------------------------------------
    # MAIN API
    # ---------------------------------------------------------
    def explain(self, original_query, recommended_query, workload_summary, llm_insights):
        """
        Returns an explanation object containing:
        - structural_changes
        - workload_evidence
        - semantic_explanation
        - refined_query
        """

        orig_canon, orig_ast = canonicalize_query(original_query)
        new_canon, new_ast = canonicalize_query(recommended_query)

        if not orig_ast or not new_ast:
            return {
                "error": "Failed to parse queries."
            }

        structural_changes = self._compute_structural_diff(orig_ast, new_ast)
        workload_evidence = self._extract_workload_evidence(structural_changes, workload_summary)
        semantic_reason = self._generate_semantic_explanation(structural_changes, llm_insights)

        return {
            "structural_changes": structural_changes,
            "workload_evidence": workload_evidence,
            "semantic_explanation": semantic_reason,
            "refined_query": recommended_query
        }

    # ---------------------------------------------------------
    # DIFF ENGINE
    # ---------------------------------------------------------
    def _compute_structural_diff(self, orig_ast, new_ast):
        """
        Detect:
        - new filters
        - new group-by attributes
        - new joins
        """

        diff_parts = []

        # Filters
        orig_preds = set(extract_predicates(orig_ast))
        new_preds = set(extract_predicates(new_ast))
        added_preds = list(new_preds - orig_preds)
        for p in added_preds:
            diff_parts.append(f"Added filter: {p}")

        # Group-by
        orig_groups = set(extract_groupby(orig_ast))
        new_groups = set(extract_groupby(new_ast))
        added_groups = list(new_groups - orig_groups)
        for g in added_groups:
            diff_parts.append(f"Added GROUP BY: {g}")

        # Joins
        orig_joins = set(extract_joins(orig_ast))
        new_joins = set(extract_joins(new_ast))
        added_joins = list(new_joins - orig_joins)
        for j in added_joins:
            diff_parts.append(f"Added join pattern: {j}")

        if not diff_parts:
            diff_parts.append("No structural changes detected.")

        return diff_parts

    # ---------------------------------------------------------
    # WORKLOAD EVIDENCE
    # ---------------------------------------------------------
    def _extract_workload_evidence(self, diff_parts, summary):
        """
        Given structural diff pieces, find workload support evidence.
        """
        evidence_texts = []

        for change in diff_parts:
            if "filter" in change.lower():
                filter_expr = change.replace("Added filter: ", "")
                freq = dict(summary["frequent_filters"]).get(filter_expr, 0)
                evidence_texts.append(f"Filter '{filter_expr}' appears {freq} times in the workload.")

            if "group by" in change.lower():
                gexpr = change.replace("Added GROUP BY: ", "")
                freq = dict(summary["frequent_groupby"]).get(gexpr, 0)
                evidence_texts.append(f"GROUP BY '{gexpr}' appears {freq} times in the workload.")

            if "join pattern" in change.lower():
                jexpr = change.replace("Added join pattern: ", "")
                freq = dict(summary["frequent_joins"]).get(jexpr, 0)
                evidence_texts.append(f"Join pattern '{jexpr}' appears {freq} times in the workload.")

        if not evidence_texts:
            return "No workload-based evidence found."

        return "\n".join(evidence_texts)

    # ---------------------------------------------------------
    # SEMANTIC EXPLANATION
    # ---------------------------------------------------------
    def _generate_semantic_explanation(self, diff_parts, llm_insights):
        """
        Map structural changes to LLM narrative.
        """
        narrative = llm_insights.get("narrative", "").lower()

        reasons = []
        for change in diff_parts:
            keywords = change.lower().split()
            if any(k in narrative for k in keywords):
                reasons.append(f"{change} aligns with workload theme: {llm_insights['narrative']}")

        if not reasons:
            return "The refinement is structurally valid, but no semantic alignment was detected."

        return "\n".join(reasons)
