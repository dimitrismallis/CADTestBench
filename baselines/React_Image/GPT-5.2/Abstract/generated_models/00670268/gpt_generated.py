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
        # ---- Parameters (mm) ----
        d1 = 80.0
        h1 = 160.0
    
        # 2nd cylinder: 1/4 diameter, 1/8 height of 1st
        d2 = d1 / 4.0
        h2 = h1 / 8.0
    
        # 3rd cylinder: 1/2 diameter, 2x height of 2nd
        d3 = d2 / 2.0
        h3 = h2 * 2.0
    
        # Offset of 2nd cylinder "slightly below the center" on the base face
        offset_y = -d1 * 0.15
    
        r1, r2, r3 = d1 / 2.0, d2 / 2.0, d3 / 2.0
    
        # ---- Model ----
        # Main cylinder: extrude from Z=0 upward, then shift so it spans [-h1/2, +h1/2]
        main = (
            cq.Workplane("XY")
            .circle(r1)
            .extrude(h1)
            .translate((0, 0, -h1 / 2.0))
        )
    
        # 2nd cylinder: protruding from top base of main cylinder
        with_second = (
            main
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, offset_y)
            .circle(r2)
            .extrude(h2, combine=True)
        )
    
        # 3rd cylinder: protruding further outward, concentric with 2nd
        with_third = (
            with_second
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, offset_y)
            .circle(r3)
            .extrude(h3, combine=True)
        )
    
        return with_third
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670268/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670268/gpt_generated.step')
