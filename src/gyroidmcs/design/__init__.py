"""Geometry-aware experimental-design utilities."""

from gyroidmcs.design.distances import empirical_wasserstein_1d, pair_separation
from gyroidmcs.design.view_selection import select_minimax_views

__all__ = [
    "empirical_wasserstein_1d",
    "pair_separation",
    "select_minimax_views",
]
