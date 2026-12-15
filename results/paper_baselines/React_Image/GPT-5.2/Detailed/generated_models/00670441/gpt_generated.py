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
        side = 1.00328
        height = 0.271665
    
        # For a regular n-gon: side = 2*R*sin(pi/n)  => R = side / (2*sin(pi/n))
        n = 8
        R = side / (2.0 * math.sin(math.pi / n))
    
        # Build octagon and extrude
        part = (
            cq.Workplane("XY")
            .polygon(n, 2 * R)     # CadQuery polygon uses circum-diameter
            .extrude(height)
        )
    
        # Transformations: rotate about Z, then about X, then translate
        part = (
            part
            .rotate((0, 0, 0), (0, 0, 1), 22.4)
            .rotate((0, 0, 0), (1, 0, 0), -90)
            .translate((-0.176576, 0, 0.286546))
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670441/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670441/gpt_generated.step')
