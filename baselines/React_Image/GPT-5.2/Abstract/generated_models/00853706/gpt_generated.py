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
        # --- Parameters ---
        r1 = 20.0          # circumradius of base hex
        r2 = 14.0          # circumradius of 2nd hex
        r3 = 9.5           # circumradius of 3rd hex
        tri_r = 7.0        # circumradius of triangle
    
        h1 = 6.0           # extrusion heights (decreasing)
        h2 = 4.5
        h3 = 3.2
        h4 = 2.2
    
        # rotations chosen so vertices do not line up between layers
        a1 = 0.0
        a2 = 15.0
        a3 = 37.0
        a4 = 73.0
    
        # --- Model ---
        result = (
            cq.Workplane("XY")
            .polygon(6, 2 * r1)                # diameter = 2*R
            .rotate((0, 0, 0), (0, 0, 1), a1)
            .extrude(h1)
    
            .faces(">Z").workplane()
            .polygon(6, 2 * r2)
            .rotate((0, 0, 0), (0, 0, 1), a2)
            .extrude(h2)
    
            .faces(">Z").workplane()
            .polygon(6, 2 * r3)
            .rotate((0, 0, 0), (0, 0, 1), a3)
            .extrude(h3)
    
            .faces(">Z").workplane()
            .polygon(3, 2 * tri_r)
            .rotate((0, 0, 0), (0, 0, 1), a4)
            .extrude(h4)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00853706/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00853706/gpt_generated.step')
