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
        sides = 8
        across_flats = 40.0   # distance between opposite sides
        height = 15.0         # extrusion height
    
        # CadQuery polygon() uses a circumscribed circle diameter (across corners).
        # Convert across-flats (2*apothem) -> circumdiameter (2*R):
        # apothem a = R * cos(pi/n)  =>  2a = 2R*cos(pi/n)  =>  R = (across_flats/2)/cos(pi/n)
        R = (across_flats / 2.0) / math.cos(math.pi / sides)
        circum_diameter = 2.0 * R
    
        result = (
            cq.Workplane("XY")
            .polygon(sides, circum_diameter)   # regular octagon centered at origin
            .extrude(height)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670441/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670441/gpt_generated.step')
