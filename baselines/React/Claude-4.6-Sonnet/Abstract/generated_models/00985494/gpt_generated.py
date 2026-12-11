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
        # Parameters for the regular (isosceles) trapezoid
        bottom_width = 60.0   # length of the bottom base
        top_width = 30.0      # length of the top base
        trap_height = 40.0    # height of the trapezoid
        extrude_depth = 20.0  # depth of the prism (extrusion distance)
    
        # Calculate the x-offset for the top corners
        # For a regular (isosceles) trapezoid, the top is centered over the bottom
        offset = (bottom_width - top_width) / 2.0  # = 15.0
    
        # Define the four corners of the trapezoid
        # Bottom-left, bottom-right, top-right, top-left
        # Centered at origin: bottom goes from -bottom_width/2 to +bottom_width/2
        bx = bottom_width / 2.0  # 30.0
        tx = top_width / 2.0     # 15.0
    
        # Draw the trapezoid using the Sketch API and extrude
        result = (
            cq.Workplane("XY")
            .sketch()
            .polygon([
                (-bx, 0),
                ( bx, 0),
                ( tx, trap_height),
                (-tx, trap_height),
            ])
            .finalize()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00985494/gpt_generated.stl')
