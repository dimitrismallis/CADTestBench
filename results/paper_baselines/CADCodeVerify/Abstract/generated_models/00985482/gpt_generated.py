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
        # Parameters for the outer trapezoid
        outer_width = 60    # bottom width
        outer_top_width = 40  # top width
        outer_height = 40   # height of the trapezoid
        thickness = 10      # extrusion thickness
    
        # Parameters for the inner (hole) trapezoid
        margin = 5  # margin between outer and inner trapezoid
        inner_width = outer_width - 2 * margin
        inner_top_width = outer_top_width - 2 * margin
        inner_height = outer_height - 2 * margin
    
        # Outer trapezoid points (centered at origin)
        ow = outer_width / 2
        otw = outer_top_width / 2
        oh = outer_height
    
        outer_pts = [
            (-ow, 0),
            (ow, 0),
            (otw, oh),
            (-otw, oh),
            (-ow, 0)
        ]
    
        # Inner trapezoid points (centered at origin)
        iw = inner_width / 2
        itw = inner_top_width / 2
        ih = inner_height
    
        # Offset inner trapezoid upwards by margin to keep margins even
        y_offset = margin
    
        inner_pts = [
            (-iw, y_offset),
            (iw, y_offset),
            (itw, ih + y_offset),
            (-itw, ih + y_offset),
            (-iw, y_offset)
        ]
    
        # Create the outer trapezoid and cut the inner one
        result = (
            cq.Workplane("XY")
            .polyline(outer_pts).close()
            .extrude(thickness)
            .faces(">Z")
            .workplane()
            .polyline(inner_pts).close()
            .cutBlind(-thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00985482/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00985482/gpt_generated.step')
