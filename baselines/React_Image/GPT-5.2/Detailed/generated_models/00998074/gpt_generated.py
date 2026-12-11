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
        # --- Given dimensions (units as provided) ---
        bulb_d = 0.358436
        bulb_r = bulb_d / 2.0
    
        rect_len = 0.192347   # along X
        rect_w = 0.592709     # along Y
        rect_h2d = 7.0 * rect_w  # tall dimension in Y (per prompt)
    
        overlap = 0.02193
    
        hole_d = 0.052367
        hole_offset_from_top = 0.048552
    
        extrude_depth = 0.029536
    
        # 2D placement: bulb at origin; stem above it in +Y with overlap
        stem_bottom_y = bulb_r - overlap
        stem_center_y = stem_bottom_y + rect_h2d / 2.0
        stem_top_y = stem_bottom_y + rect_h2d
    
        # --- Build as 3D solids then boolean union (reliable) ---
        bulb = cq.Workplane("XY").circle(bulb_r).extrude(extrude_depth)
    
        stem = (
            cq.Workplane("XY")
            .center(0.0, stem_center_y)
            .rect(rect_len, rect_h2d)
            .extrude(extrude_depth)
        )
    
        solid = bulb.union(stem)
    
        # Hole near top edge of rectangle: place on top face and cut through
        hole_center_y = stem_top_y - hole_offset_from_top
        solid = (
            solid
            .faces(">Z")
            .workplane(centerOption="ProjectedOrigin")
            .center(0.0, hole_center_y)
            .hole(hole_d)
        )
    
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998074/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998074/gpt_generated.step')
