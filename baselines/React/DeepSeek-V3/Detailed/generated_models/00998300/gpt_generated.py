import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Convert all dimensions from meters to mm
        vertical_length = 0.036 * 1000  # 36mm
        vertical_width = 0.0135 * 1000  # 13.5mm
        vertical_height = 0.9 * 1000  # 900mm
    
        horizontal_length = 0.24 * 1000  # 240mm
        horizontal_width = vertical_width  # same as vertical part
        horizontal_height = vertical_length  # same extrusion as vertical part
        top_offset = 0.15 * 1000  # 150mm from top
    
        # Create vertical part (centered on XY plane)
        vertical = (
            cq.Workplane("XY")
            .rect(vertical_length, vertical_width)
            .extrude(vertical_height)
        )
    
        # Create horizontal part (centered on vertical part)
        horizontal = (
            vertical.faces(">Z")  # Select top face
            .workplane(offset=-top_offset)  # Offset 150mm down from top
            .center(0, 0)  # Center on vertical part
            .rect(horizontal_length, horizontal_width)
            .extrude(horizontal_height)
        )
    
        return vertical.union(horizontal)
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00998300/gpt_generated.stl')
