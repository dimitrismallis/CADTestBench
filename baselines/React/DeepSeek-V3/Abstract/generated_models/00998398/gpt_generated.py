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

        extrude = 0.75
        mid_length = 0.234841
        bottom_length = 0.11742
        top_height = 0.204477
        bottom_height = 0.279461

        mid_shift = 0.004644
        bottom_shift = 0.002349

        pts = [

            (0,top_height),
            (-mid_length/2+mid_shift,0),
            (-bottom_length/2+bottom_shift,-bottom_height),
            (bottom_length/2+bottom_shift,-bottom_height),
            (mid_length/2+mid_shift,0),
        ]

        part = (
            cq.Workplane("XZ")
            .polyline(pts)
            .close()
            .extrude(extrude)
        )

        return part

    final_result = create_cad()

    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00998398/gpt_generated.stl')
