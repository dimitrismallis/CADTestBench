import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 1.5
        W = 0.413793
        H = 0.031034
    
        cut_L = (L - 1.28276) / 2.0          # 0.10862
        cut_W = W - 0.31034                  # 0.103453
        fillet_r = 0.025
    
        # --- Step 1: Base plate ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Two cutout sketches (left and right) with fillets on the inner long-edge corners ---
        # Rectangle centered at sketch origin. For the left cutout, inner edge is +X, so fillet vertices >X.
        left_cut_sk = (
            cq.Sketch()
            .rect(cut_L, cut_W)
            .vertices(">X")
            .fillet(fillet_r)
        )
    
        # For the right cutout, inner edge is -X, so fillet vertices <X.
        right_cut_sk = (
            cq.Sketch()
            .rect(cut_L, cut_W)
            .vertices("<X")
            .fillet(fillet_r)
        )
    
        # Positions: centered in Y, flush to the left/right outer edges of the plate
        x_left = -(L / 2.0 - cut_L / 2.0)
        x_right = (L / 2.0 - cut_L / 2.0)
    
        # --- Step 3: Place both cutout sketches on top face and cut through thickness ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .placeSketch(left_cut_sk.moved(x=x_left), right_cut_sk.moved(x=x_right))
            .cutBlind(-H)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
    
        base_vol = L * W * H
        cut_area = (cut_L * cut_W) - 2.0 * (fillet_r**2) * (1.0 - math.pi / 4.0)
        expected_vol = base_vol - 2.0 * cut_area * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 4, f"Cylindrical faces (from 4 filleted corners): expected 4, got {cyl_faces}"
    
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00998088/gpt_generated.stl')
