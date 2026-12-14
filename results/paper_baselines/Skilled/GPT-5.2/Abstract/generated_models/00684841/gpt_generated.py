
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    outer_r = 40.0          # outer radius of the sector
    inner_r = 36.0          # inner radius for the cut (slightly smaller)
    angle_deg = 50.0        # sector angle (minor sector)
    height = 20.0           # extrusion height

    # --- Helper: build a sector wire on the XY plane, centered at origin ---
    def sector_wire(r: float, ang_deg: float) -> cq.Workplane:
        a = math.radians(ang_deg)
        p1 = (r, 0.0)
        p2 = (r * math.cos(a), r * math.sin(a))
        # Create a closed wire: center -> p1 -> arc to p2 -> back to center
        return (
            cq.Workplane("XY")
            .moveTo(0.0, 0.0)
            .lineTo(p1[0], p1[1])
            .radiusArc(p2, r)   # arc of radius r from p1 to p2
            .close()
        )

    # --- 1) Outer sector, extruded to a solid ---
    outer = sector_wire(outer_r, angle_deg).extrude(height)

    # --- 2) Inner sector on top face, cut down to hollow it out ---
    # Place the inner sector on the top face and cut through the full height.
    # (Using cutThruAll ensures the cut removes material all the way down.)
    final_result = (
        outer
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .add(sector_wire(inner_r, angle_deg))
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00684841/gpt_generated.stl")