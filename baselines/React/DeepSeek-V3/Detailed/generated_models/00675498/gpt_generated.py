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
        # Create the base rectangle (0.75 length, 0.664347 width)
        result = cq.Workplane("XY").rect(0.75, 0.664347)
    
        # Add the trapezoid to one end of the rectangle
        # Position it at the top end (Y+ direction) of the rectangle
        result = (result
            .moveTo(0, 0.3321735)  # Move to top edge center (half of 0.664347)
            .hLineTo(0.280836/2)  # Half of shorter base to the right
            .lineTo(0.562673/2, 0.3321735 + 0.374227)  # Diagonal to longer base
            .hLineTo(-0.562673/2)  # Half of longer base to the left
            .lineTo(-0.280836/2, 0.3321735)  # Back to starting point
            .close()  # Close the wire
        )
    
        # Extrude the combined sketch to specified depth
        result = result.extrude(0.664347)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00675498/gpt_generated.stl')
