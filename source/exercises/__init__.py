# SPDX-License-Identifier: GPL-3.0-or-later
"""All exercises. A new one goes into the module that fits; a helper's name must not exist in another module."""
import bpy  # noqa: F401  brings mathutils with it, so it comes first

from exercises import barbell, bodyweight, cables, core, dumbbells, machines
from scene import Scene

MODULES = barbell, dumbbells, bodyweight, core, machines, cables
EXERCISES = {key: spec for m in MODULES for key, spec in m.EXERCISES.items()}


class Session(barbell.Barbell, dumbbells.Dumbbells, bodyweight.Bodyweight, core.Core, machines.Machines, cables.Cables, Scene):
    """s = Session('squat'); s.pose(.5)"""

    def __init__(self, key):
        super().__init__(key, EXERCISES[key])
