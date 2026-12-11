
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Rectangle dimensions: width W, height H = 2/3 * W
    W = 90.0
    H = W * 2 / 3  # 60mm

    # Square cutout: side = 1/3 * W = 30mm
    sq = W / 3  # 30mm

    # The rectangle is centered at origin in XY plane
    # Rectangle spans: x in [-W/2, W/2], y in [-H/2, H/2]
    # Top edge center is at (0, H/2)
    # Square cutout top edge coincident with top edge of rectangle -> top of square at y = H/2
    # Square extends downward by sq, so bottom of square at y = H/2 - sq = 30 - 30 = 0 (center of rectangle)
    # Square is centered horizontally: x in [-sq/2, sq/2]

    # Build the profile using a polygon (closed wire) via lineTo
    # Start at bottom-left of rectangle, go clockwise or counter-clockwise
    # Rectangle corners: BL(-45,-30), BR(45,-30), TR(45,30), TL(-45,30)
    # Cutout: top-left(-15,30), top-right(15,30), bottom-right(15,0), bottom-left(-15,0)
    # 
    # Trace the outer shape with the cutout as a notch from the top:
    # Start at BL of rectangle, go counter-clockwise (or use polyline)
    # 
    # Points (counter-clockwise from bottom-left):
    # 1. (-W/2, -H/2)  bottom-left
    # 2. ( W/2, -H/2)  bottom-right
    # 3. ( W/2,  H/2)  top-right
    # 4. ( sq/2, H/2)  top-right of cutout opening
    # 5. ( sq/2, H/2 - sq)  bottom-right of cutout
    # 6. (-sq/2, H/2 - sq)  bottom-left of cutout
    # 7. (-sq/2, H/2)  top-left of cutout opening
    # 8. (-W/2,  H/2)  top-left of rectangle
    # back to 1

    pts = [
        (-W/2, -H/2),
        ( W/2, -H/2),
        ( W/2,  H/2),
        ( sq/2, H/2),
        ( sq/2, H/2 - sq),
        (-sq/2, H/2 - sq),
        (-sq/2, H/2),
        (-W/2,  H/2),
    ]

    extrude_depth = 10.0  # 10mm extrusion depth

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00681999/gpt_generated.stl")