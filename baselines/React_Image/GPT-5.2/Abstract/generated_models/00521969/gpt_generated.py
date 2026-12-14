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
        side = 40.0
        corner_r = 6.0
        height = 12.0
    
        # Make a square prism, then round the vertical edges to create a rounded square footprint
        result = (
            cq.Workplane("XY")
            .rect(side, side)
            .extrude(height)
            # Select the 4 vertical edges and fillet them
            .edges("|Z")
            .fillet(corner_r)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521969/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00521969/gpt_generated.step')
