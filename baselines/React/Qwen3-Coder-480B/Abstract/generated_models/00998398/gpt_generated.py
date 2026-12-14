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
        # Define vertices for a more clearly irregular pentagon
        # Making the bottom edge more obviously the shortest
        vertices = [
            (-1.5, 0, 0),    # Bottom left
            (1.5, 0, 0),     # Bottom right (shortest edge: 3 units)
            (3, 2, 0),       # Right side
            (0, 4, 0),       # Top
            (-4, 3, 0)       # Left side (longer sides to make it clearly irregular)
        ]
    
        # Create the pentagon sketch
        pentagon = cq.Workplane("XY")
        pentagon = pentagon.moveTo(vertices[0][0], vertices[0][1])
        for i in range(1, len(vertices)):
            pentagon = pentagon.lineTo(vertices[i][0], vertices[i][1])
        pentagon = pentagon.close()
    
        # Calculate approximate height of the pentagon (from bottom to top)
        # Bottom is at y=0, top is at y=4, so height is 4
        height = 4
        extrude_distance = 2 * height - 1  # Almost two times the height (7 units)
    
        # Extrude the pentagon
        result = pentagon.extrude(extrude_distance)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00998398/gpt_generated.stl')
