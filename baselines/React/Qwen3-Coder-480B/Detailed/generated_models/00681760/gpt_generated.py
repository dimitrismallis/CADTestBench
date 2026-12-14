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
        rect_length = 0.525
        rect_width = 0.75
        rect_height = 0.1125
        trap_short_base = 0.3
        trap_height = rect_height
    
        # Create the base rectangle
        result = cq.Workplane("XY").box(rect_length, rect_width, rect_height, centered=False)
    
        # Move to the top face of the rectangle (this will be where we attach the trapezium)
        # The rectangle goes from (0,0,0) to (rect_length, rect_width, rect_height)
        # So the top face is at z = rect_height
    
        # Calculate offset to center the trapezium top
        x_offset = (rect_length - trap_short_base) / 2
    
        # Create trapezium shape on top of the rectangle
        # We'll create it at the correct position directly
        trap_workplane = cq.Workplane("XY").workplane(offset=rect_height)
    
        # Define points for trapezium (inverted)
        trap_points = [
            (x_offset, 0),  # Bottom left of trapezium (narrower base)
            (x_offset + trap_short_base, 0),  # Bottom right of trapezium (narrower base)
            (rect_length, trap_height),  # Top right (wider base, matches rectangle length)
            (0, trap_height)  # Top left (wider base, matches rectangle length)
        ]
    
        # Create trapezium and extrude it
        trap_result = trap_workplane.polyline(trap_points).close().extrude(rect_width)
    
        # Combine the rectangle and trapezium
        result = result.union(trap_result)
    
        # Center the object in 3D space
        bbox = result.val().BoundingBox()
        center_x = (bbox.xmin + bbox.xmax) / 2
        center_y = (bbox.ymin + bbox.ymax) / 2
        center_z = (bbox.zmin + bbox.zmax) / 2
    
        result = result.translate((-center_x, -center_y, -center_z))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00681760/gpt_generated.stl')
