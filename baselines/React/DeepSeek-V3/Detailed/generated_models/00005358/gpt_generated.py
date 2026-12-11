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
        # Create ring with specified dimensions
        outer_diameter = 1.5
        inner_diameter = 1.45232
        height = 0.01463
    
        ring = (
            cq.Workplane("XY")
            .cylinder(height, outer_diameter/2)  # Outer cylinder
            .faces(">Z")
            .workplane()
            .circle(inner_diameter/2)  # Inner circle
            .cutBlind(height)  # Cut through entire height
        )
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00005358/gpt_generated.stl')
