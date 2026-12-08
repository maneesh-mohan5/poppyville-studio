"""Cost estimation (WORKING arithmetic on ESTIMATED inputs). Live spend tracking in records/production_log.json
starts when the owner approves the first paid test."""
from .estimator import billed_seconds, estimate_episode_cost, monthly_projection, scenarios

__all__ = ["billed_seconds", "estimate_episode_cost", "monthly_projection", "scenarios"]
