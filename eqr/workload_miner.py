# eqr/workload_miner.py

import os
from collections import Counter, defaultdict
from eqr.sql_parser import canonicalize_query, extract_predicates, extract_joins, extract_groupby


class WorkloadMiner:
    def __init__(self):
        self.workload_queries = []
        self.filters_counter = Counter()
        self.groupby_counter = Counter()
        self.join_counter = Counter()
        self.session_transitions = []

    # ---------------------------------------------------------
    # 2.1 Load SQL workload
    # ---------------------------------------------------------
    def load_workload(self, path):
        """
        Loads a workload from a folder of .sql files or a single .sql file.
        """
        if os.path.isdir(path):
            files = [os.path.join(path, f) for f in os.listdir(path) if f.endswith(".sql")]
        else:
            files = [path]

        for file in files:
            with open(file, "r") as f:
                sql_text = f.read()
                self.workload_queries.append(sql_text)

    # ---------------------------------------------------------
    # 2.2–2.4 Mine patterns from all queries
    # ---------------------------------------------------------
    def mine_patterns(self):
        """
        Extract frequent filters, joins, group-bys from workload.
        """
        for q in self.workload_queries:
            canonical, ast = canonicalize_query(q)
            if ast is None:
                continue

            # Extract filters
            predicates = extract_predicates(ast)
            for p in predicates:
                self.filters_counter[p] += 1

            # Extract joins
            joins = extract_joins(ast)
            for j in joins:
                self.join_counter[j] += 1

            # Extract GROUP BY
            groups = extract_groupby(ast)
            for g in groups:
                self.groupby_counter[g] += 1

    # ---------------------------------------------------------
    # 2.5 Detect session transitions
    # ---------------------------------------------------------
    def mine_transitions(self):
        """
        Detect query-to-query transitions in the workload.
        Assumes queries in each .sql file are in sequence.
        """
        for qfile in self.workload_queries:
            # Convert file into list of queries separated by semicolon
            queries = [q.strip() for q in qfile.split(";") if q.strip()]

            canonical_forms = []
            for q in queries:
                canonical, ast = canonicalize_query(q)
                if canonical:
                    canonical_forms.append(canonical)

            # Store transitions like A->B, B->C
            for i in range(len(canonical_forms)-1):
                transition = (canonical_forms[i], canonical_forms[i+1])
                self.session_transitions.append(transition)

    # ---------------------------------------------------------
    # 2.6 Produce structured summary for LLM + UI
    # ---------------------------------------------------------
    def build_summary(self, top_k=10):
        """
        Returns a structured summary of mined workload patterns.
        """
        summary = {
            "frequent_filters": self.filters_counter.most_common(top_k),
            "frequent_joins": self.join_counter.most_common(top_k),
            "frequent_groupby": self.groupby_counter.most_common(top_k),
            "session_transitions": self.session_transitions[:top_k]
        }

        return summary
