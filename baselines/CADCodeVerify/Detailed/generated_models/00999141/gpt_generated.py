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
        bottom_len = 0.628103
        top_len = 0.240157
        height = 0.722001
        base_angle_deg = 70
        top_shift = 0.009237  # right shift of top edge from bottom center
        extrude_thickness = 0.011084
        final_left_shift = 0.018474
    
        # Calculate the coordinates of the four corners
        # Bottom edge: from (-bottom_len/2, 0) to (bottom_len/2, 0)
        # Top edge: from (-top_len/2 + top_shift, height) to (top_len/2 + top_shift, height)
        p1 = (-bottom_len/2, 0)
        p2 = (bottom_len/2, 0)
        p3 = (top_len/2 + top_shift, height)
        p4 = (-top_len/2 + top_shift, height)
        points = [p1, p2, p3, p4]
    
        # Create the trapezium sketch
        sketch = (
            cq.Sketch()
            .segment(p1, p2)
            .segment(p2, p3)
            .segment(p3, p4)
            .segment(p4, p1)
            .assemble()
        )
    
        # Extrude and translate
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(extrude_thickness)
            .translate((-final_left_shift, 0, 0))
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00999141/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00999141/gpt_generated.step')
