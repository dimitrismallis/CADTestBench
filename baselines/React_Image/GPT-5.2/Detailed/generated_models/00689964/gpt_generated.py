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
        # Parameters (units as given)
        hex_side = 0.61859
        head_h = 0.214286
    
        shank_d = 0.321427
        shank_h = 0.75025
    
        # For a regular hexagon: side length s equals circumradius R
        hex_circumradius = hex_side
    
        result = (
            cq.Workplane("XY")
            # Hex head
            .polygon(6, 2 * hex_circumradius)   # polygon expects circumscribed circle diameter
            .extrude(head_h)
            # Shank (bolt) from top face, centered
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(shank_d / 2.0)
            .extrude(shank_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00689964/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00689964/gpt_generated.step')
