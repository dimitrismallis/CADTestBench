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
        # --- Parameters ---
        top_len = 160.0     # X size of starting rectangle
        top_wid = 90.0      # Y size of starting rectangle
        corner_cut = 15.0   # right triangle leg length removed from each corner
        top_thk = 6.0       # thickness of the surface
    
        hex_d = 60.0        # parameter to polygon(6, hex_d) (across-vertices)
        hex_col_h = 70.0    # height of hex columns
    
        # hexagon centers near ends
        x_inset = corner_cut + 5.0
        hex_x = top_len / 2.0 - x_inset
    
        hx = top_len / 2.0
        hy = top_wid / 2.0
    
        # --- Make rectangular plate first (solid) ---
        plate = cq.Workplane("XY").rect(top_len, top_wid).extrude(top_thk)
    
        # --- Cut 4 corner triangular prisms through the thickness to form octagon ---
        corner_defs = [
            ( hx,  hy, -1, -1),  # top-right (inward -X,-Y)
            (-hx,  hy,  1, -1),  # top-left  (inward +X,-Y)
            (-hx, -hy,  1,  1),  # bottom-left (inward +X,+Y)
            ( hx, -hy, -1,  1),  # bottom-right (inward -X,+Y)
        ]
    
        cutters = cq.Workplane("XY")
        for (cx, cy, sx, sy) in corner_defs:
            cutters = (
                cutters
                .moveTo(cx, cy)
                .lineTo(cx + sx * corner_cut, cy)
                .lineTo(cx, cy + sy * corner_cut)
                .close()
            )
    
        oct_top = (
            plate
            .cut(cutters.extrude(top_thk + 0.5))  # slightly overcut for robustness
        )
    
        # --- Add two regular hexagonal columns protruding from the top face ---
        result = (
            oct_top
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(-hex_x, 0.0), (hex_x, 0.0)])
            .polygon(6, hex_d)
            .extrude(hex_col_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998698/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998698/gpt_generated.step')
