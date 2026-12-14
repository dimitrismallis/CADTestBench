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
        length = 50  # mm
        width = 30   # mm 
        height = 5   # mm
        hole_diameter = 3  # mm
        hole_spacing = 8   # mm between holes
    
        # Create the base rectangular object
        result = cq.Workplane("XY").box(length, width, height)
    
        # Determine which face to put holes on (top face)
        # Position holes toward one side (let's say the -X side)
        # Holes will be aligned along the Y axis
    
        # Calculate hole positions - aligned along Y axis, toward -X side
        hole_x_pos = -length/2 + 5  # 5mm from the -X edge
        hole_y_positions = [-hole_spacing, 0, hole_spacing]  # Three holes along Y axis
    
        # Create workplane on top face and add the three holes
        hole_points = [(hole_x_pos, y) for y in hole_y_positions]
    
        result = (result.faces(">Z")
                  .workplane()
                  .pushPoints(hole_points)
                  .hole(hole_diameter))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997373/gpt_generated.stl')
