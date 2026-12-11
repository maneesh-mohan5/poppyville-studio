"""General-audience mode (explainers, true stories, science facts, quizzes). Additive: the children's show is untouched.
See docs/general-audience-mode-spec.md and docs/general-audience-script-format.md."""
from .explainer import validate_explainer
from .narrator import cast_narrator
from .research import validate_research

__all__ = ["cast_narrator", "validate_explainer", "validate_research"]
