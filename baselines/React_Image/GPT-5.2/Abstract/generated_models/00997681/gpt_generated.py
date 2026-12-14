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
        length = 120.0      # long dimension (X)
        width  = 30.0       # short dimension (Y)
        height = 12.0       # extrusion (Z)
        fillet_r = 8.0      # corner radius on two corners of one long edge
    
        # Make the base prism
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Fillet only the two vertical edges located at the +Y long side corners:
        # (+Y, +X) and (+Y, -X)
        result = (
            result
            .edges("|Z and >Y and (>X or <X)")
            .fillet(fillet_r)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997681/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997681/gpt_generated.step')
