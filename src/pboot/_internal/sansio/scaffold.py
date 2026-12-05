"""Compatibility alias for :mod:`pboot.sansio.scaffold`.

The scaffold of Pboot 3.x held the routing and hook registration methods
that are now part of :class:`pboot.Blueprint` and
:class:`pboot.Pboot`.
"""

from __future__ import annotations

from pboot.blueprints import Blueprint as Scaffold

__all__ = ["Scaffold"]
