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
        side_length = 1.00328
        height = 0.271665
    
        # For a regular octagon with side length s:
        # R = s / (2 * sin(π/n)) where n=8
        n = 8
        R = side_length / (2 * math.sin(math.pi / n))
        diameter = 2 * R  # diameter of circumscribed circle
    
        # Create octagon and extrude
        result = (
            cq.Workplane("XY")
            .polygon(n, diameter)
            .extrude(height)
        )
    
        # Rotate 22.4 degrees around Z-axis
        result = result.rotate((0, 0, 0), (0, 0, 1), 22.4)
    
        # Rotate -90 degrees around X-axis
        result = result.rotate((0, 0, 0), (1, 0, 0), -90)
    
        # Translate to (-0.176576, 0, 0.286546)
        result = result.translate((-0.176576, 0, 0.286546))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670441/gpt_generated.stl')
