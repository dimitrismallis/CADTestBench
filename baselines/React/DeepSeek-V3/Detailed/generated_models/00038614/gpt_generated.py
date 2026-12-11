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
        # Parameters
        outer_size = 1.5
        padding = 0.17649
        height = 0.00265
    
        # Calculate inner size
        inner_size = outer_size - 2*padding
    
        # Create frame by cutting inner from outer before extrusion
        frame = (
            cq.Workplane("XY")
            .rect(outer_size, outer_size)  # Outer square
            .rect(inner_size, inner_size)  # Inner square
            .extrude(height)               # Extrude the frame profile
        )
    
        return frame
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00038614/gpt_generated.stl')
