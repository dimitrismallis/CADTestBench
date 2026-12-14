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
        height = 0.75
        outer_d = 0.078575
        inner_d = 0.058318
        cut_d = 0.078654
    
        # Main hollow cylinder
        outer_cyl = cq.Workplane("XY").cylinder(height, outer_d / 2)
        inner_cyl = cq.Workplane("XY").cylinder(height, inner_d / 2)
        hollow_cyl = outer_cyl.cut(inner_cyl)
    
        # Create the semi-circular cut shape
        # Draw a half-circle (semi-circle) on the YZ plane, then extrude along X
        cut_length = outer_d * 2  # Make sure it's long enough to cut through the cylinder
    
        # Create a half-circle profile
        semi_circle = (
            cq.Workplane("YZ")
            .center(0, 0)
            .moveTo(0, 0)
            .radiusArc((0, cut_d / 2), cut_d / 2)
            .radiusArc((0, -cut_d / 2), cut_d / 2)
            .close()
            .extrude(cut_length, both=True)
        )
    
        # Position the semi-circular cut at the middle of the main cylinder
        # Centered at Z = height/2, X = 0, Y = 0
        semi_circle = semi_circle.translate((0, 0, height / 2))
    
        # Subtract the semi-circular cut from the hollow cylinder
        result = hollow_cyl.cut(semi_circle)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520402/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520402/gpt_generated.step')
