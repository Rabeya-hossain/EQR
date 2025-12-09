class LLMInterpreter:
    def __init__(self):
        pass

    def interpret_summary(self, summary):
        return {
            "themes": [
                "Frequent drill-down analysis",
                "Temporal grouping in revenue queries"
            ],
            "intents": [
                "Analyze top-selling artists",
                "Explore year-wise revenue trends"
            ],
            "narrative": (
                "The workload shows repeated filtering on artist names and "
                "year-based exploration patterns. This indicates analysts regularly "
                "perform drill-down analysis and temporal revenue investigations."
            )
        }
