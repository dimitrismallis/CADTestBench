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
        # --- Parameters (mm) ---
        outer_od = 80.0          # outer diameter of large cylinder
        outer_wall = 4.0         # wall thickness
        height = 60.0            # cylinder height
    
        cap_thickness = 4.0      # bottom closing disk thickness (inside/outside not specified; make solid)
        tiny_hole_d = 6.0        # tiny hollow circle diameter (hole)
    
        outer_r = outer_od / 2.0
        inner_r = outer_r - outer_wall
    
        # --- Large hollow cylinder (annulus extruded) ---
        cyl = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(height)  # extrude up (+Z)
        )
    
        # --- Bottom circle to close it (cap disk) ---
        cap = (
            cq.Workplane("XY")
            .circle(outer_r)
            .extrude(cap_thickness)
        )
    
        model = cyl.union(cap)
    
        # --- Tiny hollow circle in the middle of the circle (cut a small hole through the cap) ---
        model = (
            model.faces("<Z")
            .workplane(centerOption="CenterOfMass")
            .hole(tiny_hole_d, depth=cap_thickness)
        )
    
        return model
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00522355/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00522355/gpt_generated.step')
