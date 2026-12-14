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
        # Define the dimensions
        base_length = 0.95149
        height = 0.15482
        extrude_depth = 0.11183
    
        # Create the triangle using the fluent API
        # Start at the left corner of the base
        result = (
            cq.Workplane("XY")
            .moveTo(-base_length/2, 0)
            .lineTo(base_length/2, 0)    # Draw the base to the right corner
            .lineTo(0, height)           # Draw the right side to the top
            .close()                     # Close the triangle by drawing the left side
            .extrude(extrude_depth)      # Extrude to create the 3D object
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520453/gpt_generated.stl')
