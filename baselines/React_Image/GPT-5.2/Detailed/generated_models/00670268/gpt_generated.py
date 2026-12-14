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
        # --- Given dimensions (units as provided) ---
        h1 = 0.75
        d1 = 0.470339
        r1 = d1 / 2
    
        h2 = 0.082627
        d2 = 0.152542
        r2 = d2 / 2
    
        h3 = 0.190678
        d3 = 0.075981
        r3 = d3 / 2
    
        padding_from_edge = 0.247881  # from outer edge of cylinder 1
    
        # Place the 2nd/3rd cylinders "slightly below center" on the +Y/-Y axis.
        # Interpret padding as distance from the outer edge to the small cylinder centerline:
        # offset magnitude = r1 - padding
        y_off = -(r1 - padding_from_edge)
    
        # --- Model ---
        base = cq.Workplane("XY").cylinder(h1, r1)  # centered on origin (Z from -h1/2 .. +h1/2)
    
        # Add 2nd cylinder on the top circular face, offset in Y
        boss2 = (
            base.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, y_off)
            .circle(r2)
            .extrude(h2, combine=True)
        )
    
        # Add 3rd cylinder concentric with 2nd, protruding further outward from the same side
        boss3 = (
            boss2.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, y_off)
            .circle(r3)
            .extrude(h3, combine=True)
        )
    
        # Rotate entire assembly by -90 degrees around Y axis
        result = boss3.rotate((0, 0, 0), (0, 1, 0), -90)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670268/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670268/gpt_generated.step')
