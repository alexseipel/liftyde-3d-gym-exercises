# SPDX-License-Identifier: GPL-3.0-or-later
"""All exercises. A new one goes into the module that fits; a helper's name must not exist in another module."""
import bpy  # noqa: F401  brings mathutils with it, so it comes first

from exercises import bands, barbell, bodyweight, cables, common, core, dumbbells, kettlebells, machines, smith
from scene import Scene

MODULES = barbell, dumbbells, kettlebells, bodyweight, core, machines, smith, cables, bands
EXERCISES = {key: spec for m in MODULES for key, spec in m.EXERCISES.items()}


class Session(barbell.Barbell, dumbbells.Dumbbells, kettlebells.Kettlebells, bodyweight.Bodyweight, core.Core, machines.Machines, smith.Smith,
              cables.Cables, bands.Bands, common.Common, Scene):
    """s = Session('squat'); s.pose(.5)"""

    def __init__(self, key, **options):
        super().__init__(key, EXERCISES[key], **options)
