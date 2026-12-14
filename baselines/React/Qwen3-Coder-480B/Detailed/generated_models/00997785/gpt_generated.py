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
        # Define parameters
        hex_side_length = 1.50001
        hex_height = 0.409382
        square_side_length = 0.867904
        square_height = 0.272921
    
        # Calculate diameter for hexagon (d = 2 * s / sqrt(3))
        hex_diameter = 2 * hex_side_length / math.sqrt(3)
    
        # Create the hexagonal base
        hex_base = cq.Workplane("XY").polygon(6, hex_diameter).extrude(hex_height)
    
        # Create the square, rotate it 45 degrees, and position it on top of the hexagon
        square = (
            cq.Workplane("XY")
            .center(0, 0)  # Ensure it's centered
            .rect(square_side_length, square_side_length)
            .rotateAboutCenter((0, 0, 1), 45)  # Rotate 45 degrees around Z-axis
            .extrude(square_height, combine=False)  # Extrude upward
            .translate((0, 0, hex_height))  # Position on top of hexagon
        )
    
        # Combine both parts
        result = hex_base.union(square)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997785/gpt_generated.stl')
