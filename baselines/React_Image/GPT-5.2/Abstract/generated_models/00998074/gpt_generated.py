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
        bulb_r = 10.0
    
        stem_w = 6.0
        stem_h = 7.0 * stem_w  # height about 7x width
    
        # Small overlap for robust union (touching but not "fully merged")
        overlap = 0.25
    
        thickness = 3.0
    
        hole_d = 2.5
        hole_from_top = 5.0  # down from stem top edge
    
        # Place bulb center at origin.
        # Place stem ABOVE bulb so stem bottom touches bulb at y=+bulb_r (slight overlap)
        stem_bottom_y = bulb_r - overlap
        stem_center_y = stem_bottom_y + stem_h / 2.0
        stem_top_y = stem_bottom_y + stem_h
    
        # --- 2D profile (closed region) ---
        base = (
            cq.Workplane("XY")
            .circle(bulb_r)
            .center(0, stem_center_y)
            .rect(stem_w, stem_h)
            .combine()
        )
    
        solid = base.extrude(thickness)
    
        # --- Hole near top of stem (through hole) ---
        hole_y = stem_top_y - hole_from_top
        solid = (
            solid.faces(">Z")
            .workplane(centerOption="ProjectedOrigin")
            .pushPoints([(0.0, hole_y)])
            .hole(hole_d)
        )
    
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998074/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998074/gpt_generated.step')
