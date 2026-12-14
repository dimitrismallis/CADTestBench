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
        r_outer = 30.0          # radius of the outer disk
        r_cut = 26.0            # radius of the cutting disk
        cut_offset_x = 14.0     # offset so the cut disk only partially overlaps -> pointed crescent ends
        thickness = 8.0         # extrusion thickness
        cutter_extra = 4.0      # extra height to guarantee full cut
    
        # Outer disk (from Z=0 to Z=thickness)
        outer = cq.Workplane("XY").circle(r_outer).extrude(thickness)
    
        # Cutting cylinder (make taller than needed and drop it down a bit)
        cutter_h = thickness + cutter_extra
        cutter = (
            cq.Workplane("XY")
            .center(cut_offset_x, 0)
            .circle(r_cut)
            .extrude(cutter_h)
            .translate((0, 0, -cutter_extra / 2.0))
        )
    
        crescent = outer.cut(cutter)
        return crescent
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00673733/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00673733/gpt_generated.step')
