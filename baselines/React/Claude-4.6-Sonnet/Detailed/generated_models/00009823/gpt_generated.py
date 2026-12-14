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
        side_length = 1.5
        height = 0.016238
    
        # For a regular hexagon, the circumradius (center to vertex) equals the side length
        # polygon() takes nSides and diameter (circumscribed circle diameter)
        diameter = 2 * side_length  # = 3.0
    
        result = (
            cq.Workplane("XY")
            .polygon(6, diameter)
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00009823/gpt_generated.stl')
