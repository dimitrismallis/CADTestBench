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
        length = 80.0   # X direction
        width = 40.0    # Y direction
        thickness = 8.0
    
        hole_d = 12.0
        hole_x_offset = -8.0  # negative X = closer to left side
    
        # --- Model ---
        plate = cq.Workplane("XY").rect(length, width).extrude(thickness)
    
        result = (
            plate.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(hole_x_offset, 0)
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670231/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670231/gpt_generated.step')
