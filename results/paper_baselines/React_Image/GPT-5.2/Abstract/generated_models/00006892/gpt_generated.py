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
        length = 120.0
        width  = 30.0
        height = 20.0
        cut_radius = 10.0  # semicircle radius
    
        # --- Base solid: long rectangular prism ---
        base = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # --- Cut: semicircle extruded along the length (half-cylinder removal) ---
        # Build a semicircle profile on the left end face (plane normal to X),
        # then cut-extrude it through the full length.
        cutter = (
            cq.Workplane("YZ", origin=(-length / 2, 0, 0))
            .moveTo(0, -cut_radius)                 # (Y,Z) coordinates on YZ plane
            .radiusArc((0, cut_radius), cut_radius) # semicircle from bottom to top
            .close()                                # close with a diameter line
            .extrude(length, combine=False)         # extrude in +X direction
        )
    
        result = base.cut(cutter)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00006892/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00006892/gpt_generated.step')
