"""Quality control. Story validation is WORKING; technical video QC (ffprobe checks, loudness, caption
legibility, character-consistency review) is PROPOSED - see docs/animation-test-plan.md."""
from .report import Issue, Report
from .story_validator import validate_episode

__all__ = ["Issue", "Report", "validate_episode"]
