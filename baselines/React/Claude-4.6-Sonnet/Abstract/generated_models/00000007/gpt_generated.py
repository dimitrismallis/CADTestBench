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
        # Create an extruded circle (cylinder) with radius 10mm and height 20mm
        result = (
            cq.Workplane("XY")
            .circle(10)       # Draw a circle with radius 10mm
            .extrude(20)      # Extrude it 20mm upward along Z axis
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00000007/gpt_generated.stl')
