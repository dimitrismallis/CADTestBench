
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    dia = 0.375
    r = dia / 2.0
    h = 0.691189

    # Slice definition:
    # We model the "cutting plane" by creating an oversized wedge-like cutting solid
    # formed from a triangular profile in the XZ plane, then extruded along Y.
    #
    # In XZ:
    #   A = ( +r, 0 )  base on one side
    #   B = ( +r, h )  up to top at same side
    #   C = ( +r - 0.208765, h ) along the top toward center (length given)
    # Then the face through these points, extruded along Y, acts as a cutting tool.
    top_len = 0.208765

    # Main cylinder (Z up), centered on XY, base at Z=0
    cyl = cq.Workplane("XY").circle(r).extrude(h)

    # Build cutting tool: large prism with a triangular face in XZ, extruded along Y
    # Make it wide in Y and also extend in X so it fully intersects the cylinder.
    y_span = dia * 4.0
    x_extend = dia * 4.0

    tri_pts = [(r, 0.0), (r, h), (r - top_len, h)]
    cutter = (
        cq.Workplane("XZ")
        .polyline(tri_pts)
        .close()
        # Extrude symmetrically in Y so the tool spans the whole cylinder
        .extrude(y_span, both=True)
        # Also thicken/extend the cutter "to the right" so it becomes a half-space-like tool
        .translate((x_extend / 2.0, 0, 0))
        .box(x_extend, y_span, h * 2.0, centered=(True, True, True))
    )

    # The above "cutter" box is a simplification; to get a clean planar slice,
    # construct a proper wedge prism and subtract it.
    wedge = (
        cq.Workplane("XZ")
        .polyline(tri_pts)
        .close()
        .extrude(y_span, both=True)
        # Add a large rectangular extension so the cutting body removes one side
        .union(
            cq.Workplane("XY")
            .box(x_extend, y_span, h * 2.0, centered=True)
            .translate((x_extend / 2.0 + r, 0, h / 2.0))
        )
    )

    sliced = cyl.cut(wedge)

    # Rotate/adjust final object for orientation and positioning:
    # - rotate so the slice face is presented more clearly (optional but requested)
    # - move base to Z=0 (already), keep centered in XY
    final_result = (
        sliced
        .rotate((0, 0, 0), (0, 1, 0), 0)   # keep as-is; placeholder for "adjust"
        .rotate((0, 0, 0), (0, 0, 1), 0)   # keep as-is
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00036518/gpt_generated.stl")