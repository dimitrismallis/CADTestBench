
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    outer_size = 40.0   # outer square side length
    inner_size = 32.0   # inner (smaller) square side length
    extrude_height = 5.0  # extrusion height for each layer

    # Create the bottom (larger) square layer
    bottom = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .extrude(extrude_height)
    )

    # Create the top (smaller) square layer, placed on top of the bottom layer
    top = (
        cq.Workplane("XY")
        .workplane(offset=extrude_height)
        .rect(inner_size, inner_size)
        .extrude(extrude_height)
    )

    # Combine both layers
    final_result = bottom.union(top)
    return final_result

final_result = create_cad()
