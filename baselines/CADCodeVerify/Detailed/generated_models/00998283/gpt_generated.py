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
        # Dimensions
        base = 0.3
        top = 0.225
        height = 0.1875
        length = 0.75
    
        # Calculate the four vertices of the isosceles trapezium, centered at (0,0)
        # Bottom base centered at y = -height/2, top base at y = +height/2
        y_bot = -height / 2
        y_top = height / 2
        x_bot_left = -base / 2
        x_bot_right = base / 2
        x_top_left = -top / 2
        x_top_right = top / 2
    
        # Define the points in order (counterclockwise)
        pts = [
            (x_bot_left, y_bot),   # bottom left
            (x_bot_right, y_bot),  # bottom right
            (x_top_right, y_top),  # top right
            (x_top_left, y_top),   # top left
        ]
    
        # Create the sketch and extrude
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(length)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998283/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998283/gpt_generated.step')
