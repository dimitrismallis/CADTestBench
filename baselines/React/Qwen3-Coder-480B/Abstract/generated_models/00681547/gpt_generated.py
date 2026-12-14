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
        # Create an irregular hexagon using the fluent API
        width = 50
        height = 30
        cut_length = 10  # How much to cut off from each corner
    
        half_width = width / 2
        half_height = height / 2
    
        # Define the six points of the irregular hexagon
        # Starting from bottom left, going clockwise
        points = [
            (-half_width + cut_length, -half_height),  # Bottom left cut
            (half_width - cut_length, -half_height),   # Bottom right cut
            (half_width, -half_height + cut_length),   # Right side transition
            (half_width - cut_length, half_height),    # Top right cut
            (-half_width + cut_length, half_height),   # Top left cut
            (-half_width, half_height - cut_length)    # Left side transition
        ]
    
        # Create the hexagon using the polyline method and extrude
        result = cq.Workplane("XY").polyline(points).close().extrude(5)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00681547/gpt_generated.stl')
