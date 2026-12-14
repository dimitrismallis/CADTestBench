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
        length = 80.0   # shared elongated edge length
        width  = 40.0   # extent away from the shared edge
        height = 3.0    # marginal extrusion thickness
    
        # Floor plate: long in X, wide in Y, thin in Z; anchored so the shared edge is along X at Y=0
        floor = (
            cq.Workplane("XY")
            .box(length, width, height, centered=(True, False, False))  # X centered, Y/Z start at origin
            .translate((0, 0, 0))
        )
    
        # Wall plate: same size, but rotated up 90° about X axis so it stands in Z
        # Start from the same base prism definition and rotate about the X-axis through the shared edge line.
        wall = (
            cq.Workplane("XY")
            .box(length, width, height, centered=(True, False, False))
            .rotate((0, 0, 0), (1, 0, 0), 90)  # rotate around X axis (the elongated shared edge)
        )
    
        # Union them into one corner part
        result = floor.union(wall)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00002221/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00002221/gpt_generated.step')
