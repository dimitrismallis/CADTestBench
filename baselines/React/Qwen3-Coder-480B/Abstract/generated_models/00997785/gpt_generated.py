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
        hex_radius = 20  # Radius of the hexagon (distance from center to vertex)
        hex_height = 10  # Height of the hexagon extrusion
        square_size = 15  # Size of the square (side length)
        square_height = 15  # Height of the square extrusion
        fillet_radius = 1  # Radius for edge filleting
    
        # Create the hexagon base
        hexagon = cq.Workplane("XY").polygon(6, hex_radius).extrude(hex_height)
    
        # Create a smaller square on top of the hexagon, rotated 45 degrees
        square = (
            cq.Workplane("XY")
            .workplane(offset=hex_height)  # Position at the top of the hexagon
            .rect(square_size, square_size)
            .rotateAboutCenter((0, 0, 1), 45)  # Rotate 45 degrees around Z-axis
            .extrude(square_height)
        )
    
        # Combine both shapes
        result = hexagon.union(square)
    
        # Fillet the exposed vertical edges of the combined shape
        result = result.edges("|Z").fillet(fillet_radius)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997785/gpt_generated.stl')
