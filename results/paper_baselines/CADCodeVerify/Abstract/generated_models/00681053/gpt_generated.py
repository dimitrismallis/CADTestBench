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
        page_w = 40
        page_h = 60
        thickness = 3
        angle_deg = 120  # angle between pages
        half_angle = angle_deg / 2
    
        # Calculate points for the open book shape
        a = math.radians(half_angle)
        # Left page points
        L0 = (0, 0)
        L1 = (0, page_h)
        L2 = (
            -page_w * math.cos(a),
            page_h + page_w * math.sin(a)
        )
        L3 = (
            -page_w * math.cos(a),
            page_w * math.sin(a)
        )
        # Right page points
        R3 = (
            page_w * math.cos(a),
            page_w * math.sin(a)
        )
        R2 = (
            page_w * math.cos(a),
            page_h + page_w * math.sin(a)
        )
        R1 = (0, page_h)
        R0 = (0, 0)
    
        # Walk: L0 -> L1 -> L2 -> L3 -> R3 -> R2 -> R1 -> R0 -> close
        points = [L0, L1, L2, L3, R3, R2, R1, R0]
    
        s = (
            cq.Sketch()
            .polygon(points)
        )
    
        result = (
            cq.Workplane("XY")
            .placeSketch(s)
            .extrude(thickness)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681053/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681053/gpt_generated.step')
