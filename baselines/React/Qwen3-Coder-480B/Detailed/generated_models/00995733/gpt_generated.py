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
        # Define the dimensions
        horizontal_length = 0.024896
        vertical_length = 0.752339
        extrude_depth = 0.018672
    
        # Create points for the L-shape
        points = [
            (0, 0),  # Start point
            (horizontal_length, 0),  # End of horizontal section
        ]
    
        # Add points for the curved section
        # Create a smooth curve from the end of horizontal to vertical direction
        curve_height = vertical_length * 0.3  # Height of the curved section
        for i in range(1, 8):
            t = i / 7.0
            # Bezier-like curve from horizontal to vertical
            x = horizontal_length * (1 - t**1.5)
            y = curve_height * (t**1.5)
            points.append((x, y))
    
        # Add the straight vertical section
        remaining_height = vertical_length - curve_height
        for i in range(1, 4):
            t = i / 3.0
            x = points[-1][0]  # Keep x constant (vertical line)
            y = curve_height + t * remaining_height
            points.append((x, y))
    
        # Create the 2D wire and extrude
        result = cq.Workplane("XY").polyline(points).close().extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00995733/gpt_generated.stl')
