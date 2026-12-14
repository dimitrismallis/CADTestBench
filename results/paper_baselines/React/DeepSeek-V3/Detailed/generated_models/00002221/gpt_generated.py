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
        # Create the floor rectangle (XY plane)
        floor = (cq.Workplane("XY")
                 .rect(0.75, 0.0625)
                 .extrude(0.0034))
    
        # Create the wall rectangle (XZ plane) with precise edge alignment
        wall = (cq.Workplane("XZ")
                .rect(0.75, 0.0034)
                .extrude(0.0625)
                .translate((0, 0.0625 - 0.0034/2, 0.0034/2)))  # Precise edge alignment
    
        # Combine both rectangles
        combined = floor.union(wall)
    
        return combined
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00002221/gpt_generated.stl')
