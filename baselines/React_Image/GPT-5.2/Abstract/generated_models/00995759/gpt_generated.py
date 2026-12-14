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
        # --- Parameters (mm) ---
        length = 80.0   # longer side along X
        width  = 40.0   # shorter side along Y
        height = 20.0   # extrusion height along Z
    
        semi_radius = 15.0
        cut_depth = 12.0  # depth of the cut into the top face
    
        # --- Base: rectangle sketch -> extrude ---
        base = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # --- Semi-circular cutout on the top face ---
        # Diameter lies along X (the longer side), located on the +Y long edge.
        y_edge = width / 2.0
        xL, xR = -semi_radius, semi_radius
    
        # Use a 3-point arc to guarantee a semicircle:
        # endpoints at (xL, y_edge) and (xR, y_edge), midpoint at (0, y_edge - semi_radius)
        # so it bulges inward toward -Y.
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(xL, y_edge)
            .lineTo(xR, y_edge)  # flat edge (diameter) on the long side
            .threePointArc((0.0, y_edge - semi_radius), (xL, y_edge))
            .close()
            .cutBlind(-cut_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00995759/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00995759/gpt_generated.step')
