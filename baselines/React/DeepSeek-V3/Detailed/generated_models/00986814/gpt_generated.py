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
        # Create the rectangular base
        result = (
            cq.Workplane("XY")
            .rect(0.25, 0.75)  # Create rectangle with given dimensions
            .extrude(0.02)     # Extrude to specified height
        )
    
        # Add two small cylinders on one end
        result = (
            result.faces(">Z")  # Select top face
            .workplane()        # Create workplane on top face
            .center(0.075, 0)   # Move 0.075 units from center towards one end
            .rarray(0.1, 0.3, 2, 1)  # Two cylinders spaced 0.1 units apart, centered along Y-axis
            .circle(0.035)      # Create circles with radius 0.035 (diameter 0.07)
            .extrude(0.04)      # Extrude circles to form cylinders
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00986814/gpt_generated.stl')
