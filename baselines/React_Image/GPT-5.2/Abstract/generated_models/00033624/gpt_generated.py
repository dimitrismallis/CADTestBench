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
        # Parameters (mm)
        length = 120.0
        width = 25.0
        thickness = 6.0
    
        hole_d = 6.0
        end_margin = 12.0          # distance of hole centers from the end face
        hole_spacing = 12.0        # spacing between the two holes along width direction
    
        # Base plate
        plate = cq.Workplane("XY").rect(length, width).extrude(thickness)
    
        # Holes near the +X end, symmetric about centerline in Y
        x_hole = (length / 2.0) - end_margin
        y_off = hole_spacing / 2.0
    
        result = (
            plate
            .faces(">Z").workplane()
            .pushPoints([(x_hole, -y_off), (x_hole, y_off)])
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00033624/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00033624/gpt_generated.step')
