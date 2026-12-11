
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the polyline points for the 'h' shape
    points = [
        (-0.05430806, 0.05735744),
        (-0.05430806, -0.05851911),
        (-0.04704762, -0.05851911),
        (-0.0383351,  -0.00217813),
        ( 0.00232334, -0.00217813),
        ( 0.0116167,  -0.06200412),
        ( 0.01742505, -0.06200412),
        ( 0.01452087,  0.01030982),
        (-0.02875133,  0.01030982),
        (-0.0450147,   0.05735744),
        (-0.05430806,  0.05735744),  # back to start (will be closed)
    ]

    # Build the 2D profile on the XY plane
    # Start from the first point, draw lines to each subsequent point, then close
    sketch = cq.Workplane("XY")

    # Move to the first point and build the polyline
    wire = (
        sketch
        .moveTo(points[0][0], points[0][1])
        .polyline(points[1:])
        .close()
    )

    # Extrude along Z-axis by 0.1016 meters
    extruded = wire.extrude(0.1016)

    # Scale by the given factor
    scale_factor = 7.38186180173805
    scaled = extruded.val().scale(scale_factor)

    # Wrap back into a Workplane
    result = cq.Workplane("XY").add(scaled)

    # Rotate -90 degrees around X-axis
    result = result.rotate((0, 0, 0), (1, 0, 0), -90)

    # Rotate -90 degrees around Z-axis
    result = result.rotate((0, 0, 0), (0, 0, 1), -90)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00037135/gpt_generated.stl")