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
        length = 0.725228
        height = 0.103604
    
        # Define the vertices based on the given coordinates
        vertices = [
            (0, 0),
            (length, 0),
            (0.932436, length/4 + 0.0155),
            (1.05676, length/2),
            (0.932436, length - (length/4 + 0.0155)),
            (length, length),
            (0, length)
        ]
    
        # Create the pentagon-like shape by drawing it point by point
        result = (
            cq.Workplane("XY")
            .moveTo(*vertices[0])  # Start at first point
        )
    
        # Add lines to each subsequent point
        for point in vertices[1:]:
            result = result.lineTo(*point)
    
        # Close the shape and extrude
        result = (
            result.close()  # Connect back to start
            .extrude(height)  # Extrude to specified height
            .translate((0, -length/2, 0))  # Center vertically
            .rotate((0, 0, 0), (1, 0, 0), 90)  # Rotate to stand upright
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00039777/gpt_generated.stl')
