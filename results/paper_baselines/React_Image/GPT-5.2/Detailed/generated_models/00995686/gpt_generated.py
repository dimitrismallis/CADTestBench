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
        od = 0.702675
        wall = 0.049281
        width = 0.75
    
        orad = od / 2.0
        irad = orad - wall
        if irad <= 0:
            raise ValueError("Wall thickness too large for given outer diameter.")
    
        # --- Base hollow cylinder (tube) ---
        outer = cq.Workplane("XY").cylinder(width, orad, centered=(True, True, True))
        inner = cq.Workplane("XY").cylinder(width + 0.02, irad, centered=(True, True, True))  # a touch longer for clean cut
        tube = outer.cut(inner)
    
        # --- Cutting box to remove a sector ---
        # Box dimensions: OD x OD in X/Y, and same width in Z.
        # Place it so it intersects the tube and removes a portion (a "segment" missing).
        # Offset in +X so it doesn't remove the entire tube.
        cut_box = (
            cq.Workplane("XY")
            .box(od, od, width + 0.02, centered=(True, True, True))
            .translate((orad * 0.65, 0, 0))
        )
    
        result = tube.cut(cut_box)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00995686/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00995686/gpt_generated.step')
