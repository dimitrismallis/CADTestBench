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
        rect_length = 0.985934  # Making this the longer dimension
        rect_width = 0.043025   # Making this the shorter dimension
        extrude_height = 1.39258
    
        # Calculate cut parameters
        target_middle_width = 0.563939
        cut_from_each_end = (rect_length - target_middle_width) / 2  # = 0.2109975
    
        # For a proper hexagon from cutting rectangle corners,
        # we need to define how deep the cuts are vertically.
        # Since not specified, assuming a reasonable depth.
        # Given the very small height (0.043025), if we cut the full height,
        # we'd have no middle section. So let's assume we cut half the height.
        cut_depth = rect_width / 2  # = 0.0215125
    
        # Create the irregular hexagon by defining its 6 vertices
        # Going clockwise from bottom-left:
        points = [
            (0, 0),  # Bottom-left corner
            (rect_length, 0),  # Bottom-right corner
            (rect_length, cut_depth),  # Start of cut on right side
            (rect_length - cut_from_each_end, rect_width),  # Top-right point after cut
            (cut_from_each_end, rect_width),  # Top-left point after cut
            (0, cut_depth),  # Start of cut on left side
        ]
    
        # Create the hexagon
        wp = cq.Workplane("XY")
        hexagon = wp.polyline(points).close()
    
        # Extrude to form the 3D tile
        result = hexagon.extrude(extrude_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00681547/gpt_generated.stl')
