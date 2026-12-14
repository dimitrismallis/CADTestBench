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
        plate_x = 80.0
        plate_y = 60.0
        plate_thk = 8.0
    
        big_hole_d = 30.0
        small_hole_d = 10.0
        small_hole_offset_x = 25.0  # center-to-center offset from origin
    
        # --- Model ---
        result = (
            cq.Workplane("XY")
            .rect(plate_x, plate_y)
            .extrude(plate_thk)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            # Large center circle (empty = cut hole)
            .circle(big_hole_d / 2).cutThruAll()
            # Two small circles left/right of the large circle
            .pushPoints([(-small_hole_offset_x, 0), (small_hole_offset_x, 0)])
            .circle(small_hole_d / 2).cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00034239/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00034239/gpt_generated.step')
