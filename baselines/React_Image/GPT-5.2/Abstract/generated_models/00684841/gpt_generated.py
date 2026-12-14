import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm / degrees) ---
        outer_r = 40.0          # outer radius of sector
        inner_r = 36.0          # inner radius for cutout (slightly smaller)
        angle_deg = 55.0        # sector angle (minor sector)
        height = 18.0           # extrusion height
        eps = 0.2               # small tolerance for reliable cutting
    
        if inner_r <= 0 or inner_r >= outer_r:
            raise ValueError("inner_r must be > 0 and < outer_r")
    
        a = math.radians(angle_deg)
        # chord endpoints for sector boundary rays
        p1 = (outer_r, 0.0)
        p2 = (outer_r * math.cos(a), outer_r * math.sin(a))
    
        # --- Outer sector solid (extruded) ---
        outer_sector = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(*p1)
            .radiusArc(p2, outer_r)   # arc about origin
            .close()
            .extrude(height)
        )
    
        # --- Inner sector cut (slightly smaller radius), same center/angle ---
        q1 = (inner_r, 0.0)
        q2 = (inner_r * math.cos(a), inner_r * math.sin(a))
    
        # Put the sketch on the top face, then cut down through the whole part
        ring_sector = (
            outer_sector
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(0, 0)
            .lineTo(*q1)
            .radiusArc(q2, inner_r)
            .close()
            .cutBlind(-(height + eps))
        )
    
        return ring_sector
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00684841/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00684841/gpt_generated.step')
