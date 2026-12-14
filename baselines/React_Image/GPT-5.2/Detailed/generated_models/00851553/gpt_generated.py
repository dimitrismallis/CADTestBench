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
        # --- Parameters (units as given) ---
        L = 1.05974
        W = 0.362338
        top_h = W
    
        inner_L = 0.954546
        inner_W = 0.261039
        cut_depth = 0.314632  # from the top downward
    
        leg_L = 0.041039   # along X
        leg_W = 0.136796   # along Y
        leg_H = 0.314632   # along Z (downward from underside)
    
        rod_d = 0.108522
        rod_z_from_leg_bottom = 0.25 * leg_H  # near bottom end
    
        # --- Benchtop (centered on origin) ---
        bench = cq.Workplane("XY").box(L, W, top_h, centered=True)
    
        # Pocket cut from the top, leaving bottom thickness = top_h - cut_depth
        bench = (
            bench
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(inner_L, inner_W)
            .cutBlind(-cut_depth)
        )
    
        # --- Legs: make as separate solids to avoid selection/stack issues ---
        x_leg = (L / 2.0) - (leg_L / 2.0)
        z_bench_bottom = -top_h / 2.0
        z_leg_center = z_bench_bottom - leg_H / 2.0
    
        left_leg = (
            cq.Workplane("XY")
            .center(-x_leg, 0)
            .box(leg_L, leg_W, leg_H, centered=True)
            .translate((0, 0, z_leg_center))
        )
        right_leg = (
            cq.Workplane("XY")
            .center(x_leg, 0)
            .box(leg_L, leg_W, leg_H, centered=True)
            .translate((0, 0, z_leg_center))
        )
    
        # Combine bench + legs
        result = bench.union(left_leg).union(right_leg)
    
        # --- Rod between inner faces of legs near their bottoms ---
        x_inner_left = -x_leg + leg_L / 2.0
        x_inner_right = x_leg - leg_L / 2.0
        rod_len = x_inner_right - x_inner_left
        x_rod_center = (x_inner_left + x_inner_right) / 2.0
    
        z_leg_bottom = z_bench_bottom - leg_H
        z_rod = z_leg_bottom + rod_z_from_leg_bottom
    
        rod = (
            cq.Workplane("YZ", origin=(x_rod_center, 0, z_rod))  # normal along X
            .circle(rod_d / 2.0)
            .extrude(rod_len, both=True)
        )
    
        result = result.union(rod)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00851553/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00851553/gpt_generated.step')
