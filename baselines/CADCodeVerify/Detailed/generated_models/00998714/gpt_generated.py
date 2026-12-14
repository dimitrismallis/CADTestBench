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
        # Parameters
        side = 0.929516
        height = 0.3
        semicircle_d = 2/3 * side  # ≈ 0.619677
        semicircle_r = semicircle_d / 2
    
        # Calculate triangle vertices (pointing down)
        # Centered at (0,0)
        h_tri = side * math.sqrt(3) / 2
        v1 = (0, -h_tri/3)  # bottom vertex (pointing down)
        v2 = (-side/2, h_tri*2/3)
        v3 = (side/2, h_tri*2/3)
    
        # Create triangle as a closed polyline
        tri = (
            cq.Workplane("XY")
            .polyline([v1, v2, v3, v1])
            .close()
            .extrude(height)
        )
    
        # Semicircle cutout at v1 (bottom vertex), flat edge flush with triangle edge
        # Center of semicircle is offset upward from v1 by semicircle_r
        semicircle_center = (0, -h_tri/3 + semicircle_r)
    
        # Cut the semicircle from the solid
        result = (
            tri
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .moveTo(semicircle_center[0], semicircle_center[1])
            .circle(semicircle_r)
            .cutBlind(-height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998714/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998714/gpt_generated.step')
