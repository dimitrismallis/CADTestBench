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
        length = 1.49973
        width = 0.16071
        thickness = 0.05357
        hole_d = 0.080357
        radius = width / 2
    
        # Main profile: rectangle with semi-circular ends
        rect_length = length - 2 * radius
    
        # Start with rectangle
        base = (
            cq.Workplane("XY")
            .rect(rect_length, width)
            .extrude(thickness)
        )
    
        # Add left semi-circular end
        left_end = (
            cq.Workplane("XY")
            .center(-rect_length/2, 0)
            .circle(radius)
            .extrude(thickness)
        )
    
        # Add right semi-circular end
        right_end = (
            cq.Workplane("XY")
            .center(rect_length/2, 0)
            .circle(radius)
            .extrude(thickness)
        )
    
        # Combine all parts
        result = base.union(left_end).union(right_end)
    
        # Positions for holes: centers of the semi-circular ends
        left_hole_x = -rect_length/2
        right_hole_x = rect_length/2
        hole_y = 0
    
        # Drill holes
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(left_hole_x, hole_y), (right_hole_x, hole_y)])
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00032961/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00032961/gpt_generated.step')
