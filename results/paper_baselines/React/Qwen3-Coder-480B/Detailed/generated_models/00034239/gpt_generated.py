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
        length = 1.5
        width = 1.2
        height = 0.15
        large_hole_diameter = 0.675
        small_hole_diameter = 0.1968
        small_hole_edge_distance = 0.033
    
        # Create the base rectangular prism
        result = cq.Workplane("XY").box(length, width, height)
    
        # Find the top face and create a workplane for drilling holes
        top_face = result.faces(">Z")
        workplane = top_face.workplane()
    
        # Create the large central hole
        result = result.faces(">Z").workplane().hole(large_hole_diameter)
    
        # Calculate positions for small holes
        # They are 0.033 units from the edges in x-direction
        small_hole_x_pos = length/2 - small_hole_edge_distance
        small_hole_positions = [(-small_hole_x_pos, 0), (small_hole_x_pos, 0)]
    
        # Create the two smaller holes
        result = result.faces(">Z").workplane().pushPoints(small_hole_positions).hole(small_hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00034239/gpt_generated.stl')
