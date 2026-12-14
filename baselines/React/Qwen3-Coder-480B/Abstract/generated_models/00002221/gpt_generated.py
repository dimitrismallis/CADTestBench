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
        # Define dimensions for both extruded rectangles
        length = 50   # Length of both rectangles
        width = 50    # Width of both rectangles  
        thickness = 5 # Height/thickness of extrusion for both rectangles
    
        # Create the first rectangle (like a floor) in XY plane and extrude slightly in Z
        floor = cq.Workplane("XY").rect(length, width).extrude(thickness)
    
        # Create the second rectangle (like a wall) in YZ plane and extrude slightly in X
        # Position it so it connects to the edge of the floor
        wall = cq.Workplane("YZ", origin=(0, 0, 0)).rect(width, length).extrude(thickness)
    
        # Combine both parts
        result = floor.union(wall)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00002221/gpt_generated.stl')
