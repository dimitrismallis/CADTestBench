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
        base_size = 40.0      # side length of bottom square
        top_size = 32.0       # side length of top square (slightly smaller)
        height = 4.0          # "marginal" extrusion height for each step
    
        result = (
            cq.Workplane("XY")
            # Bottom square
            .rect(base_size, base_size)
            .extrude(height)
            # Top square on top face, centered
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(top_size, top_size)
            .extrude(height)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00676218/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00676218/gpt_generated.step')
