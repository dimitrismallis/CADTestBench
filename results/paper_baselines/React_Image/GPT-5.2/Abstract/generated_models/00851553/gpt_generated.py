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
        top_w = 60.0                 # top width
        top_l = 3.0 * top_w          # top length (~3x width)
        top_h = top_w                # extrude depth/height equals width
        wall = 4.0                   # shell thickness for hollow top
    
        leg_w = 16.0                 # leg width (in Y)
        leg_l = 3.0 * leg_w          # leg length (~3x its width), in X
        leg_h = 3.0 * leg_w          # vertical length of each leg (~3x width)
        leg_inset = 10.0             # inset from each end of the top
    
        rod_d = leg_w * 0.9          # marginally less than leg width
        rod_z_offset = 10.0          # lift rod above the very bottom of legs
    
        # ---- Upper hollow part (rectangular tube) ----
        top = (
            cq.Workplane("XY")
            .rect(top_l, top_w)
            .extrude(top_h)
            # hollow out by removing the top face and shelling inward
            .faces(">Z")
            .shell(-wall)
        )
    
        # ---- Legs (two extruded rectangles) ----
        # Place legs by creating them directly and unioning to the top.
        # Top solid spans Z=[0, top_h]. Legs go downward from Z=0.
        x_leg = (top_l / 2.0) - leg_inset - (leg_l / 2.0)
        leg_profile_pts = [(-x_leg, 0), (x_leg, 0)]
    
        legs = (
            cq.Workplane("XY")
            .pushPoints(leg_profile_pts)
            .rect(leg_l, leg_w)
            .extrude(-leg_h)  # downward
        )
    
        bench = top.union(legs)
    
        # ---- Rod connecting the bottoms of the legs ----
        # Put rod along X axis, centered in Y, near bottom of legs.
        # It spans from inner side of left leg to inner side of right leg.
        left_leg_center_x = -x_leg
        right_leg_center_x = x_leg
        left_inner_x = left_leg_center_x + leg_l / 2.0
        right_inner_x = right_leg_center_x - leg_l / 2.0
        rod_len = max(1.0, right_inner_x - left_inner_x)
    
        rod_center_x = (left_inner_x + right_inner_x) / 2.0
        rod_center_z = -leg_h + rod_z_offset
    
        rod = (
            cq.Workplane("YZ", origin=(rod_center_x, 0, rod_center_z))
            .circle(rod_d / 2.0)
            .extrude(rod_len, both=True)  # along X
        )
    
        bench = bench.union(rod)
    
        # Light edge treatment for nicer look (optional but safe)
        bench = bench.edges("|Z and (<X or >X or <Y or >Y)").fillet(1.0)
    
        return bench
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00851553/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00851553/gpt_generated.step')
