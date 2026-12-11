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
        # Create a right triangle in the ZX plane with base=0.75 and height=0.75
        # Right angle at origin, base along X-axis, height along Z-axis
        # Then extrude along Y-axis by 0.03 and center it at Y=0
    
        # Define the triangle vertices in XZ plane:
        # (0,0), (0.75,0), (0,0.75) where X is the base and Z is the height
    
        # Using the fluent API to draw the triangle directly
        result = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(0.75, 0)    # Base along X
            .lineTo(0, 0.75)    # Height along Z
            .close()            # Back to origin
            .extrude(0.03, both=True)  # Extrude equally in both directions to center at Y=0
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00675092/gpt_generated.stl')
