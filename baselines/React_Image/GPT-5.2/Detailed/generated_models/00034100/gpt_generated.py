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
        # --- Parameters (units as given) ---
        L = 0.47368   # length (X)
        W = 0.31579   # width  (Y)
        H = 0.75      # height (Z)
    
        hole_d = 0.196206
        hole_r = hole_d / 2.0
    
        hole_top_below_top = 0.146132
        slit_w = 0.007895
        slit_depth = 0.196132
    
        # --- Base block ---
        part = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Cylindrical hole (blind) ---
        hole_cut_depth = H - hole_top_below_top
        part = (
            part
            .faces(">Z")
            .workplane(offset=-hole_top_below_top, centerOption="CenterOfMass")
            .circle(hole_r)
            .cutBlind(hole_cut_depth)
        )
    
        # --- Slit cut ---
        # Start slightly inside the hole to guarantee intersection even with tolerances.
        eps = max(1e-6, slit_w * 0.25)
        y0 = hole_r - eps
        y1 = W / 2.0
        x0 = -slit_w / 2.0
        x1 =  slit_w / 2.0
    
        if y1 > y0 and slit_w > 0:
            part = (
                part
                .faces(">Z")
                .workplane(centerOption="CenterOfMass")
                .moveTo(x0, y0).lineTo(x1, y0).lineTo(x1, y1).lineTo(x0, y1).close()
                .cutBlind(slit_depth)
            )
    
            # Optional tiny fillet on top edges of the slit for a "wire-cut" look.
            # Keep it smaller than half the slit width.
            fil = min(slit_w * 0.45, 0.002)
            if fil > 0:
                part = part.faces(">Z").edges().filter(
                    lambda e: e.BoundingBox().ymax > (W/2 - 1e-6) or e.BoundingBox().ymin > (hole_r - 5*eps)
                ).fillet(fil)
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00034100/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00034100/gpt_generated.step')
