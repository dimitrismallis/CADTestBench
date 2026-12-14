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
        outer_size = 80.0      # overall square size (X and Y)
        frame_thickness = 10.0 # wall thickness (in X/Y)
        height = 12.0          # extrusion height (Z)
    
        inner_size = outer_size - 2 * frame_thickness
        if inner_size <= 0:
            raise ValueError("frame_thickness too large for given outer_size")
    
        # --- Model ---
        frame = (
            cq.Workplane("XY")
            .rect(outer_size, outer_size)
            .extrude(height)
            .faces(">Z")
            .workplane()
            .rect(inner_size, inner_size)
            .cutThruAll()
        )
    
        return frame
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00038614/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00038614/gpt_generated.step')
