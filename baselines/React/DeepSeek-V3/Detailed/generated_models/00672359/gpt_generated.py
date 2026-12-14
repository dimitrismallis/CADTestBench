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
        # Create the base square
        result = cq.Workplane("XY").rect(0.32592, 0.32592)
    
        # Add the right triangle on top (height = half of square height)
        result = (
            result
            .moveTo(-0.32592/2, 0.32592/2)  # Move to top-left corner of square
            .lineTo(0.32592/2, 0.32592/2)   # Draw top edge of square (base of triangle)
            .lineTo(0.32592/2, 0.32592)     # Draw vertical side of triangle (half height)
            .close()  # Complete the triangle by drawing hypotenuse
        )
    
        # Extrude the combined shape
        result = result.extrude(0.023387)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00672359/gpt_generated.stl')
