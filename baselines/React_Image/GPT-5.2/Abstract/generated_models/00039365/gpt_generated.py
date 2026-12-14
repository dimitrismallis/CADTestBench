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
        height = 20.0
    
        # Parallelogram (defined by base width, vertical height in sketch, and shear offset)
        base_w = 80.0
        base_h = 50.0
        shear  = 20.0  # x-offset of the top edge relative to the bottom edge
    
        # Square hole size (kept safely inside the parallelogram)
        square_side = 25.0
    
        # --- Create parallelogram profile (counter-clockwise) ---
        # Points: (0,0) -> (base_w,0) -> (base_w+shear,base_h) -> (shear,base_h) -> close
        base = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base_w, 0)
            .lineTo(base_w + shear, base_h)
            .lineTo(shear, base_h)
            .close()
            .extrude(height)
        )
    
        # --- Cut square hole through the solid ---
        result = (
            base
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(square_side, square_side)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00039365/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00039365/gpt_generated.step')
