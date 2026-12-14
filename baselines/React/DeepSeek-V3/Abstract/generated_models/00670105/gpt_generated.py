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
        # Define pentagon parameters
        side_length = 20  # Length of the rectangular base
        height = 15       # Height from base to top point
        width = 10        # Width of the rectangular part
    
        # Create the pentagon profile with rectangular base
        profile = (
            cq.Workplane("XY")
            .moveTo(-side_length/2, -width/2)  # Start at bottom left
            .lineTo(side_length/2, -width/2)   # Draw bottom side (rectangular)
            .lineTo(side_length/2, width/2)    # Draw right side
            .lineTo(0, height)                 # Draw to apex
            .lineTo(-side_length/2, width/2)   # Draw left side
            .close()                           # Close the shape
        )
    
        # Extrude the profile to create prism
        prism = profile.extrude(10)
    
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670105/gpt_generated.stl')
