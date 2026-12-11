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
        outer_r = 15.0
        wall_t = 3.0
        inner_r = outer_r - wall_t
    
        length = 120.0  # tube length along +Z
    
        # Semi-circular cut parameters (half-cylinder cutter)
        cut_r = outer_r * 0.9      # notch radius (in YZ cross-section)
        cut_len = outer_r * 3.0    # cutter thickness along X (cuts across tube)
        mid_z = length / 2.0
    
        # --- Base hollow cylinder (tube), extruded along +Z ---
        tube = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(length)
        )
    
        # --- Semi-circular cutter profile on YZ plane at Z = mid_z ---
        # Workplane "YZ": x-axis is +Y, y-axis is +Z in 2D sketch coordinates.
        # We'll build a semicircle with diameter along +Y/-Y at constant Z, keeping the +Y half.
        semicircle_profile = (
            cq.Workplane("YZ")
            .center(0, mid_z)
            .moveTo(0, -cut_r)                 # start at (Y=0, Z=mid_z-cut_r)
            .threePointArc((cut_r, 0), (0, cut_r))  # arc through +Y side to top
            .lineTo(0, -cut_r)                 # close with straight diameter (the "flat" edge)
            .close()
        )
    
        cutter = semicircle_profile.extrude(cut_len, both=True)  # extrude along +/-X
    
        result = tube.cut(cutter)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520402/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520402/gpt_generated.step')
