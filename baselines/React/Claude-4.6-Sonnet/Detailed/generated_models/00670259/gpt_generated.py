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
        # Convert meters to millimeters
        length = 0.06 * 1000      # 60 mm
        width = 0.06 * 1000       # 60 mm
        height = 0.75 * 1000      # 750 mm
        padding = 0.0045 * 1000   # 4.5 mm wall thickness
    
        # Inner dimensions
        inner_length = length - 2 * padding   # 51 mm
        inner_width = width - 2 * padding     # 51 mm
    
        # Create outer box
        outer = cq.Workplane("XY").box(length, width, height)
    
        # Create inner box (to subtract)
        inner = cq.Workplane("XY").box(inner_length, inner_width, height)
    
        # Subtract inner from outer to create hollow pipe
        pipe = outer.cut(inner)
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670259/gpt_generated.stl')
