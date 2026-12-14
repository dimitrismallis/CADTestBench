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
        diameter = 0.374906
        height = 0.1875
    
        # Calculate circle properties
        circle_center_x = diameter / 2
        circle_center_y = diameter * 2 - 0.187124
        circle_radius = diameter / 2
    
        # Calculate polygon points
        point1 = (0, 0)
        point2 = (0, diameter)
        point3_x = diameter * 0.7 + 0.01883 - 0.0001
        point3 = (point3_x, diameter)
    
        # Create the heart shape on a single workplane
        # Start with the polygon
        heart_shape = cq.Workplane("XY").polyline([point1, point2, point3]).close()
    
        # Add the circle to the same workplane by moving to its center
        heart_shape = heart_shape.center(circle_center_x, circle_center_y).circle(circle_radius)
    
        # Extrude the combined 2D shape
        result = heart_shape.extrude(height)
    
        # Translate to center vertically (move down by half the height)
        result = result.translate((0, 0, -height/2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00857821/gpt_generated.stl')
