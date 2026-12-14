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
        base_length = 40
        base_width = 24
        base_height = 4
    
        hollow_length = base_length / 2
        hollow_width = base_width / 2
        hollow_depth = base_height * 0.8  # almost through, but leaves a bottom
    
        top_length = base_length * 0.75
        top_width = base_width * 0.75
        top_height = base_height * 0.25
    
        tiny_length = 2
        tiny_width = 1
        tiny_height = 1
    
        # Create base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .extrude(base_height)
        )
    
        # Cut centered hollow (half size)
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(hollow_length, hollow_width)
            .cutBlind(-hollow_depth)
        )
    
        # Add top rectangle (3/4 size, 1/4 height), centered
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(top_length, top_width)
            .extrude(top_height)
        )
    
        # Calculate positions for tiny rectangles
        # Place them on either side of the top rectangle's X axis (symmetry),
        # and slightly below its Y axis (so, negative Y direction from center of top)
        offset_x = (top_length / 2) - (tiny_length / 2) - 1  # 1mm from edge
        offset_y = -(top_width / 4)  # slightly below Y symmetry (centerline)
    
        tiny_rect_positions = [
            ( offset_x, offset_y),
            (-offset_x, offset_y)
        ]
    
        # Add tiny rectangles
        for x, y in tiny_rect_positions:
            result = (
                result
                .faces(">Z")
                .workplane()
                .center(x, y)
                .rect(tiny_length, tiny_width)
                .extrude(tiny_height)
            )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00522865/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00522865/gpt_generated.step')
