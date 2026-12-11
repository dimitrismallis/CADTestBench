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
        # Parameters
        rect_length = 60.0  # longer edge (X)
        rect_width = 30.0   # shorter edge (Y)
        hex_base = rect_length * 2 / 3  # base of semi-hexagon
    
        # Calculate semi-hexagon points
        s = hex_base / 2  # side length for half-hexagon (since base = 2s)
        h = s * math.sqrt(3)/2
    
        # Points for the combined profile (rectangle + semi-hexagon)
        # Start at (0,0), CCW
        pts = [
            (0, 0),  # bottom left
            (rect_length, 0),  # bottom right
            (rect_length, rect_width),  # top right
            (hex_base, rect_width),  # right base of semi-hex
            (hex_base - s/2, rect_width + h),  # right vertex
            (hex_base/2, rect_width + 2*h),  # top vertex
            (s/2, rect_width + h),  # left vertex
            (0, rect_width),  # left base of semi-hex
        ]
    
        # Build the profile and extrude
        thickness = 10.0
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(thickness)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00996368/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00996368/gpt_generated.step')
