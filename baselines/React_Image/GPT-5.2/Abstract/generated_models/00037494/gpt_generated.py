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
        # Parameters (mm)
        outer_side = 40.0
        wall_thickness = 4.0
        length_y = 80.0
    
        inner_side = outer_side - 2 * wall_thickness
        if inner_side <= 0:
            raise ValueError("wall_thickness too large for given outer_side")
    
        # Outer solid: sketch square on XZ plane, extrude along +Y
        tube = (
            cq.Workplane("XZ")
            .rect(outer_side, outer_side)
            .extrude(length_y, combine=True)  # extrude normal to XZ -> along +Y
        )
    
        # Inner cut: same plane, centered smaller square, extrude negatively along Y to cut through
        tube = (
            tube
            .faces("<Y").workplane(centerOption="CenterOfMass")
            .rect(inner_side, inner_side)
            .cutBlind(-length_y)  # negative along +Y direction -> cuts toward +Y through the part
        )
    
        return tube
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00037494/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00037494/gpt_generated.step')
