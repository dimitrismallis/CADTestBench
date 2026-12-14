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
        L = 0.337772   # length in X
        W = 0.75       # width in Y
        H = 0.021792   # base height in Z
    
        margin = 0.01816  # margin on sides and top
        extra = 0.005     # small final extrusion height
    
        # Derived cutout dimensions (centered in X; open to bottom in Y)
        cut_L = L - 2 * margin          # margin on both sides
        cut_W = W - margin              # margin on top only; cut reaches bottom
        cut_center_y = -margin / 2.0    # positions cut to touch bottom edge
    
        # --- Step 1: Base rectangular solid ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Subtract rectangle to form U-shaped opening ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, cut_center_y)
            .rect(cut_L, cut_W)
            .cutThruAll()
        )
    
        # --- Step 3: Extrude the resulting U-shaped top face upward by a small amount ---
        # Convert the selected face to pending wires before extruding.
        result = result.faces(">Z").toPending().extrude(extra)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + extra)) < TOL, f"Overall Z height: expected {H + extra}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        base_vol = L * W * H
        cut_vol = cut_L * cut_W * H
        u_area = (L * W) - (cut_L * cut_W)
        expected_vol = base_vol - cut_vol + u_area * extra
    
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / max(expected_vol, 1e-9) < 0.01, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        void_pt = (0.0, cut_center_y, H / 2)
        assert not solid.isInside(void_pt, tolerance=1e-6), f"Cutout containment: expected void at {void_pt}"
    
        left_arm_pt = (-L / 2 + margin / 2, 0.0, H / 2)
        assert solid.isInside(left_arm_pt, tolerance=1e-6), f"Left arm containment: expected solid at {left_arm_pt}"
    
        top_bridge_pt = (0.0, W / 2 - margin / 2, H / 2)
        assert solid.isInside(top_bridge_pt, tolerance=1e-6), f"Top bridge containment: expected solid at {top_bridge_pt}"
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00672098/gpt_generated.stl')
