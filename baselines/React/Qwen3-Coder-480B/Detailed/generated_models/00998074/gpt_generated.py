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
        circle_diameter = 0.358436
        circle_radius = circle_diameter / 2
    
        rect_length = 0.192347
        rect_width = 0.592709
        rect_height = 7 * rect_width  # Approximately 4.148963
    
        overlap = 0.02193
    
        hole_diameter = 0.052367
        hole_distance_from_top_edge = 0.048552
    
        extrude_depth = 0.029536
    
        # Create the circle and extrude it
        circle_solid = cq.Workplane("XY").circle(circle_radius).extrude(extrude_depth)
    
        # Create the rectangle, position it correctly, and extrude it
        # Position it so that it overlaps the circle by the specified amount
        # The rectangle should overlap the circle by 0.02193 units
        rect_y_position = circle_radius - overlap + rect_height/2  # Center position
    
        rect_solid = cq.Workplane("XY").center(0, rect_y_position).rect(rect_length, rect_height).extrude(extrude_depth)
    
        # Combine the circle and rectangle
        combined_solid = circle_solid.union(rect_solid)
    
        # Create the hole near the top of the rectangle
        # Position the hole:
        # y = rectangle_center + rectangle_height/2 - hole_distance_from_top_edge
        hole_y_position = rect_y_position + rect_height/2 - hole_distance_from_top_edge
    
        # Cut the hole
        result = combined_solid.faces(">Z").workplane().center(0, hole_y_position).hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00998074/gpt_generated.stl')
