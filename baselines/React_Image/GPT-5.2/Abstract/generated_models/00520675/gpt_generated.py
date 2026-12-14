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
        outer_r = 40.0     # outer radius of annulus
        inner_r = 25.0     # inner radius (hole)
        height  = 30.0     # extrusion height
        cap_t   = 2.0      # bottom closing thickness
    
        # --- Annulus sketch and extrusion (hollow cylinder) ---
        tube = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)          # second circle becomes an inner wire (hole)
            .extrude(height)
        )
    
        # --- Bottom circle to close the cylinder (cap) ---
        # Add a disk on the bottom face that fills the inner hole.
        # Use the inner radius so it closes flush with the inside wall.
        capped = (
            tube
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(inner_r)
            .extrude(cap_t, combine=True)
        )
    
        return capped
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520675/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520675/gpt_generated.step')
