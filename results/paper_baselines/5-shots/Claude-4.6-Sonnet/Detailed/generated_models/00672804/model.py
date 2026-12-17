
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a square base extruded to the specified height
    result = (
        cq.Workplane("XY")
        .rect(1.5, 1.5)
        .extrude(0.1125)
        .faces(">Z").workplane()
        .hole(0.15)
    )
    return result

final_result = create_cad()
