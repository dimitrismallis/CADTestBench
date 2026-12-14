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
        base_L = 1.5
        base_W = 1.2
        base_H = 0.147638
    
        pocket_L = 0.975
        pocket_W = 0.675
        pocket_depth = 0.11811
    
        top2_L = 1.25274
        top2_W = 0.982742
        top2_H = 0.041339
    
        top3_L = 0.059055
        top3_W = 0.11811
        top3_H = 0.088583
    
        # Offsets from edges of the second rectangle to the third rectangle (interpreted to its near edge)
        off_end = 0.390573   # from "end" (X edge)
        off_side = 0.314204  # from "side" (Y edge)
    
        # --- Base with centered pocket ---
        base = cq.Workplane("XY").box(base_L, base_W, base_H, centered=True)
    
        base = (
            base.faces(">Z")
                .workplane(centerOption="CenterOfMass")
                .rect(pocket_L, pocket_W)
                .cutBlind(-pocket_depth)
        )
    
        # --- Second rectangle on top of base, centered ---
        top2 = cq.Workplane("XY").box(top2_L, top2_W, top2_H, centered=True)
        top2 = top2.translate((0, 0, base_H/2 + top2_H/2))
    
        result = base.union(top2)
    
        # --- Third rectangles on top of second rectangle ---
        # Compute center offsets from second-rectangle edges:
        # near +X edge: center at (top2_L/2 - off_end - top3_L/2)
        # near +Y edge: center at (top2_W/2 - off_side - top3_W/2)
        x_off = (top2_L / 2.0) - off_end - (top3_L / 2.0)
        y_off = (top2_W / 2.0) - off_side - (top3_W / 2.0)
    
        z3 = base_H/2 + top2_H + top3_H/2
    
        third_one = (
            cq.Workplane("XY")
            .box(top3_L, top3_W, top3_H, centered=True)
            .translate((x_off, y_off, z3))
        )
    
        # Mirror on opposite side of second rectangle (opposite "end" along X)
        third_mirror = third_one.mirror(mirrorPlane="YZ")
    
        result = result.union(third_one).union(third_mirror)
    
        # --- Translate entire assembly so base is centered vertically at its half height (base bottom at Z=0) ---
        # Initially base is centered at Z=0 => bottom at -base_H/2. Move up by +base_H/2.
        result = result.translate((0, 0, base_H/2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00522865/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00522865/gpt_generated.step')
