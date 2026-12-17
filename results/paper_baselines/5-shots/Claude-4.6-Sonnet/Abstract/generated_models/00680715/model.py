
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define ring parameters
    outer_radius = 10.0   # Outer radius of the ring (mm)
    inner_radius = 7.0    # Inner radius of the ring (mm)
    extrude_length = 50.0 # Length to extrude along the X-axis (mm)

    # Create the ring profile on the YZ plane (so extrusion goes along X-axis)
    result = (
        cq.Workplane("YZ")
        .circle(outer_radius)   # Outer circle
        .circle(inner_radius)   # Inner circle (creates a hole / annular profile)
        .extrude(extrude_length)
    )

    return result

final_result = create_cad()
