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
        side_length = 1.00328
        height = 0.271665
    
        # Calculate diameter for regular octagon
        # For a regular polygon inscribed in a circle:
        # side_length = diameter * sin(π/n) where n is number of sides
        # For octagon (n=8): side_length = diameter * sin(π/8)
        # Therefore: diameter = side_length / sin(π/8)
        diameter = side_length / math.sin(math.pi / 8)
    
        # Create a regular octagon and extrude
        result = (
            cq.Workplane("XY")
            .polygon(8, diameter)
            .extrude(height)
            .rotate((0, 0, 0), (0, 0, 1), 22.4)  # Rotate around Z-axis
            .rotate((0, 0, 0), (1, 0, 0), -90)   # Rotate around X-axis
            .translate((-0.176576, 0, 0.286546)) # Translate to final position
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670441/gpt_generated.stl')
