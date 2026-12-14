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
        # Define dimensions
        length = 0.448905
        width = 0.75
        height = width / 2  # 0.375
    
        # Hole dimensions
        hole_length = 0.328467
        hole_width = 0.229927
        space_between_holes = 0.104015
    
        # Extrusion depth
        extrude_depth = 0.136861
    
        # Calculate hole positions
        # Holes are symmetrically positioned about the vertical centerline
        # Total width occupied by holes and space: 2*hole_width + space_between_holes
        total_hole_width = 2 * hole_width + space_between_holes
        # Left hole center x-position 
        left_hole_x = -total_hole_width/2 + hole_width/2
        # Right hole center x-position
        right_hole_x = total_hole_width/2 - hole_width/2
    
        # Create base solid
        result = cq.Workplane("XY").rect(length, width).extrude(extrude_depth)
    
        # Cut left hole
        result = result.faces(">Z").workplane().center(left_hole_x, 0).rect(hole_length, hole_width).cutBlind(-extrude_depth)
    
        # Cut right hole
        result = result.faces(">Z").workplane().center(right_hole_x, 0).rect(hole_length, hole_width).cutBlind(-extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997878/gpt_generated.stl')
