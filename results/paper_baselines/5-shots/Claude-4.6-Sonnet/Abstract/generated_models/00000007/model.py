
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create an extruded circle (cylinder)
    # Circle with radius 10mm, extruded 20mm in height
    result = (
        cq.Workplane("XY")
        .circle(10)       # Draw a circle with radius 10mm
        .extrude(20)      # Extrude it 20mm along the Z-axis
    )
    return result

final_result = create_cad()
