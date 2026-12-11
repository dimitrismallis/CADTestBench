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
        main_length = 1.1056
        main_width = 1.22951
        rect_length = 1.76342
        rect_width = 0.368852
        extrude_depth = 0.122951
    
        # Create the main square centered at origin
        wp = cq.Workplane("XY")
    
        # Create the main profile with protruding side rectangles
        # We'll create a single closed wire by defining all the points
    
        # Calculate half dimensions
        half_main_length = main_length / 2
        half_main_width = main_width / 2
        half_rect_width = rect_width / 2
    
        # Define points for the closed profile (going clockwise from bottom left)
        points = [
            (-half_main_length, -half_main_width),  # Bottom left of main square
            (half_main_length, -half_main_width),   # Bottom right of main square
            (half_main_length, -half_rect_width),   # Bottom of right rectangle
            (half_main_length + rect_length, -half_rect_width),  # Bottom right of right rectangle
            (half_main_length + rect_length, half_rect_width),   # Top right of right rectangle
            (half_main_length, half_rect_width),    # Top of right rectangle
            (half_main_length, half_main_width),    # Top right of main square
            (-half_main_length, half_main_width),   # Top left of main square
            (-half_main_length, half_rect_width),   # Top of left rectangle
            (-half_main_length - rect_length, half_rect_width),   # Top left of left rectangle
            (-half_main_length - rect_length, -half_rect_width),  # Bottom left of left rectangle
            (-half_main_length, -half_rect_width)   # Bottom of left rectangle
        ]
    
        # Create the wire and extrude
        result = wp.polyline(points).close().extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997065/gpt_generated.stl')
