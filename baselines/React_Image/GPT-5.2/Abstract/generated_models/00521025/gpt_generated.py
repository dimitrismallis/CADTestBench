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
        base_w = 80.0     # overall width (X)
        base_h = 50.0     # overall height (Y)
        thickness = 4.0   # slight extrusion thickness (Z)
    
        # Hole is 1/8th the size of the original rectangle in both dimensions
        hole_w = base_w / 8.0
        hole_h = base_h / 8.0
    
        # Place hole near the bottom edge (negative Y), centered horizontally (X=0)
        bottom_margin = base_h * 0.12  # keep some material at bottom
        hole_center_y = -base_h/2 + bottom_margin + hole_h/2
    
        # --- Model ---
        plate = cq.Workplane("XY").rect(base_w, base_h).extrude(thickness)
    
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, hole_center_y)          # shift near bottom
            .rect(hole_w, hole_h)              # rectangular hole, horizontal orientation
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521025/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521025/gpt_generated.step')
