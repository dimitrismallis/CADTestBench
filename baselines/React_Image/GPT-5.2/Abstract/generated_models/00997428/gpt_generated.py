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
        outer_d = 60.0
        outer_r = outer_d / 2
        height = 70.0
    
        wall = 3.0
        inner_r = outer_r - wall
    
        # Pocket depth < total height so bottom remains
        pocket_depth = height - 8.0  # leaves 8mm bottom thickness
    
        # Rod (horizontal pin)
        rod_d = 6.0
        rod_len = outer_d + 10.0     # slightly longer than bucket diameter
        rod_z = height - 12.0        # near the top
    
        # --- Bucket body: outer cylinder then inner pocket cut from top ---
        bucket = (
            cq.Workplane("XY")
            .circle(outer_r)
            .extrude(height)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(inner_r)
            .cutBlind(-pocket_depth)  # cut downward, leaving a bottom
        )
    
        # --- Rod: make on YZ plane (normal is +X), extrude along +X then shift to center it ---
        rod = (
            cq.Workplane("YZ")
            .center(0, rod_z)          # (y, z) coordinates on YZ plane
            .circle(rod_d / 2)
            .extrude(rod_len)          # along +X from x=0 to x=rod_len
            .translate((-rod_len / 2, 0, 0))  # center about x=0 so it passes through both sides
        )
    
        final_result = bucket.union(rod)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997428/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997428/gpt_generated.step')
