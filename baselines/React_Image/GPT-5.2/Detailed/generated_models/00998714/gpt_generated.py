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
        side = 0.929516
        cut_diam = 0.619677
        cut_r = cut_diam / 2.0
        height = 0.3
    
        tri_h = side * math.sqrt(3) / 2.0
    
        # Triangle vertices (centroid at origin), pointing down
        v_bottom = (0.0, -2.0 * tri_h / 3.0)
        v_tl = (-side / 2.0, tri_h / 3.0)
        v_tr = ( side / 2.0, tri_h / 3.0)
    
        # Base solid: extruded triangle
        tri_solid = (
            cq.Workplane("XY")
            .moveTo(*v_bottom)
            .lineTo(*v_tl)
            .lineTo(*v_tr)
            .close()
            .extrude(height)
        )
    
        # Semicircular cutout: ensure non-degenerate intersection by nudging center slightly upward
        bx, by = v_bottom
        eps = 1e-4
        cy = by + eps  # small upward shift into the triangle
    
        left_pt = (bx - cut_r, cy)
        right_pt = (bx + cut_r, cy)
        bottom_pt = (bx, cy - cut_r)
    
        semi_profile = (
            cq.Workplane("XY")
            .moveTo(*left_pt)
            .threePointArc(bottom_pt, right_pt)  # arc bulging downward
            .lineTo(*left_pt)                    # chord closes the semicircle
            .close()
        )
    
        cut_tool = semi_profile.extrude(height)
    
        result = tri_solid.cut(cut_tool)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998714/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998714/gpt_generated.step')
