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
        rect_length = 0.75
        rect_width = 0.605769
        extrude_height = 0.018035
    
        # Trapezium dimensions
        base_length = 0.375
        side_length = 0.028846
        angle_rad = math.radians(45)
    
        # Calculate trapezium top base length
        top_length = base_length - 2 * (side_length * math.cos(angle_rad))
    
        # Calculate trapezium height
        trap_height = side_length * math.sin(angle_rad)
    
        # Create the sketch
        # Start with rectangle centered at origin
        sketch = cq.Sketch().rect(rect_length, rect_width)
    
        # Add trapezium on the top edge (horizontal edge with length 0.75)
        # Position it slightly to the right of center
        offset_x = 0.1 * rect_length  # Slightly to the right of center
    
        # Define trapezium points (attached to top edge)
        # Bottom left of trapezium base
        bl_x = offset_x - base_length/2
        bl_y = rect_width/2  # Top edge y-coordinate
    
        # Bottom right of trapezium base
        br_x = offset_x + base_length/2
        br_y = rect_width/2
    
        # Top right of trapezium
        tr_x = offset_x + top_length/2
        tr_y = rect_width/2 + trap_height
    
        # Top left of trapezium
        tl_x = offset_x - top_length/2
        tl_y = rect_width/2 + trap_height
    
        # Add trapezium to sketch
        sketch = sketch.polygon([
            (bl_x, bl_y),
            (br_x, br_y),
            (tr_x, tr_y),
            (tl_x, tl_y)
        ])
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670960/gpt_generated.stl')
