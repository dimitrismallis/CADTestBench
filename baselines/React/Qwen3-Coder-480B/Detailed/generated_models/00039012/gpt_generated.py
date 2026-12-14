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
        # Convert inches to millimeters
        d1 = 0.70248 * 25.4  # 17.843 mm
        d2 = 0.825 * 25.4    # 20.955 mm
        h1 = 0.75 * 25.4     # 19.05 mm
        h2 = 0.01125 * 25.4  # 0.28575 mm
    
        # Create the main pipe structure using the first diameter
        # This will be our base solid
        base = cq.Workplane("XY").circle(d1/2).extrude(h1)
    
        # Make it hollow by cutting out a smaller cylinder from the center
        # But wait - if d1 is smaller than d2, this doesn't make sense for a pipe
        # Let me re-interpret: d2 is the outer diameter of the pipe, d1 is the inner
    
        # Let's assume d2 is the pipe outer diameter and d1 is the inner diameter
        pipe_outer_diameter = d2
        pipe_inner_diameter = d1
    
        # Create outer pipe cylinder
        pipe = cq.Workplane("XY").circle(pipe_outer_diameter/2).extrude(h1)
    
        # Make it hollow by cutting inner cylinder
        pipe = pipe.faces(">Z").workplane().circle(pipe_inner_diameter/2).cutBlind(-h1)
    
        # Create flange at base with the specified dimensions
        # The flange has diameter d2 and height h2
        flange = cq.Workplane("XY").circle(d2/2).extrude(h2)
    
        # Union the flange with the pipe
        result = pipe.union(flange)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00039012/gpt_generated.stl')
