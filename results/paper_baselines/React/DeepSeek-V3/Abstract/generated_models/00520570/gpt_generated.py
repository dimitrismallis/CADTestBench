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
        # Define trapezoid parameters
        long_base = 40    # width of the long base
        short_base = 20   # width of the short base
        height = 20       # height between bases
        thickness = 10    # extrusion thickness
        fillet_radius = 2 # edge fillet radius
        hole_diameter = 8 # center hole diameter
    
        # Calculate the angle needed to achieve the desired base widths
        base_diff = (long_base - short_base) / 2
        angle = math.degrees(math.atan(height / base_diff))
    
        # Create the trapezoid
        result = (
            cq.Workplane("XY")
            .sketch()
            .trapezoid(long_base, height, angle)
            .finalize()
            .extrude(thickness)
            .edges("|Z")
            .fillet(fillet_radius)
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520570/gpt_generated.stl')
