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
        # Dimensions in meters (used as numeric values)
        length = 0.61135  # meters -> used as-is
        width  = 0.36026  # meters
        height = 0.33843  # meters
    
        # Create a rectangular prism centered at the origin
        result = cq.Workplane("XY").box(length, width, height, centered=True)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00031181/gpt_generated.stl')
