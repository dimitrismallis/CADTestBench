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
        # --- Parameters (units per prompt) ---
        L = 1.48234
        W = 0.413495
        H = 0.039009
    
        # Right cutout
        right_len = 0.147465
        right_wid = 0.183609
        right_offset_from_right = 0.115044  # from right outer edge to cutout right edge
    
        # Left cutout
        left_len = 0.320737
        left_wid = 0.187173
        left_offset_from_left = 0.101171  # from left outer edge to cutout left edge
    
        # Final translations
        dx = 0.008832
        dz = H / 2.0
    
        TOL_DIM = 5e-4
    
        # Precompute cutout center X positions on the base (before translation)
        left_center_x = (-L / 2.0) + left_offset_from_left + (left_len / 2.0)
        right_center_x = (L / 2.0) - right_offset_from_right - (right_len / 2.0)
    
        # --- Step 1: Base rectangular solid (centered at origin) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        exp_vol = L * W * H
        print(f"[Step 1 - Base] BB (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected=({L:.6f},{W:.6f},{H:.6f})")
        print(f"[Step 1 - Base] BB mins/maxs x=({bb.xmin:.6f},{bb.xmax:.6f}) y=({bb.ymin:.6f},{bb.ymax:.6f}) z=({bb.zmin:.6f},{bb.zmax:.6f})")
        print(f"[Step 1 - Base] Volume={vol:.9f} expected={exp_vol:.9f}")
        print(f"[Step 1 - Base] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base] {'PASS' if (abs(bb.xlen-L)<TOL_DIM and abs(bb.ylen-W)<TOL_DIM and abs(bb.zlen-H)<TOL_DIM) else 'MISMATCH: base dims'}")
    
        # --- Step 2: Cut LEFT rectangular cutout through all ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(left_center_x, 0.0)])
            .rect(left_len, left_wid)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        exp_vol = (L * W * H) - (left_len * left_wid * H)
        print(f"[Step 2 - Left cutout] BB lens (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected unchanged=({L:.6f},{W:.6f},{H:.6f})")
        print(f"[Step 2 - Left cutout] Volume={vol:.9f} expected~={exp_vol:.9f}")
        print(f"[Step 2 - Left cutout] Faces total={result.faces().size()} (box 6 + 4 faces from through-rect cut ~10)")
        print(f"[Step 2 - Left cutout] {'PASS' if (abs(bb.xlen-L)<TOL_DIM and abs(bb.ylen-W)<TOL_DIM and abs(bb.zlen-H)<TOL_DIM) else 'MISMATCH: outer dims changed'}")
    
        # --- Step 3: Cut RIGHT rectangular cutout through all ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(right_center_x, 0.0)])
            .rect(right_len, right_wid)
            .cutThruAll()
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        cut_vol = (left_len * left_wid * H) + (right_len * right_wid * H)
        exp_vol = (L * W * H) - cut_vol
        print(f"[Step 3 - Right cutout] BB lens (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected unchanged=({L:.6f},{W:.6f},{H:.6f})")
        print(f"[Step 3 - Right cutout] Volume={vol:.9f} expected~={exp_vol:.9f}")
        print(f"[Step 3 - Right cutout] Faces total={result.faces().size()} (expected around 14, may vary slightly)")
        print(f"[Step 3 - Right cutout] Cylindrical faces={result.faces('%Cylinder').size()} expected=0")
        print(f"[Step 3 - Right cutout] {'PASS' if (abs(bb.xlen-L)<TOL_DIM and abs(bb.ylen-W)<TOL_DIM and abs(bb.zlen-H)<TOL_DIM) else 'MISMATCH: outer dims changed'}")
    
        # --- Step 4: Apply translations (X shift and Z shift) ---
        result = result.translate((dx, 0.0, dz))
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"[Step 4 - Translate] BB lens (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected=({L:.6f},{W:.6f},{H:.6f})")
        print(f"[Step 4 - Translate] BB x=({bb.xmin:.6f},{bb.xmax:.6f}) expected=({-L/2+dx:.6f},{L/2+dx:.6f})")
        print(f"[Step 4 - Translate] BB z=({bb.zmin:.6f},{bb.zmax:.6f}) expected=(0.000000,{H:.6f})")
        print(f"[Step 4 - Translate] Volume={vol:.9f} (should match Step 3)")
        print(f"[Step 4 - Translate] {'PASS' if (abs(bb.xmin-(-L/2+dx))<TOL_DIM and abs(bb.zmin-0.0)<TOL_DIM) else 'MISMATCH: translation'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL_DIM, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL_DIM, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL_DIM, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Translation checks
        assert abs(bb.zmin - 0.0) < TOL_DIM, f"Z min after vertical shift: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL_DIM, f"Z max after vertical shift: expected {H}, got {bb.zmax}"
        assert abs(bb.xmin - (-L/2.0 + dx)) < TOL_DIM, f"X min after shift: expected {-L/2.0+dx}, got {bb.xmin}"
        assert abs(bb.xmax - ( L/2.0 + dx)) < TOL_DIM, f"X max after shift: expected { L/2.0+dx}, got {bb.xmax}"
    
        # Volume check
        expected_vol = (L * W * H) - ((left_len * left_wid * H) + (right_len * right_wid * H))
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.4f})"
    
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Face count sanity (6 + 4 + 4 = 14 typically; allow small variance)
        face_count = result.faces().size()
        assert 14 <= face_count <= 18, f"Face count: expected in [14,18], got {face_count}"
    
        # Void checks at mid-height: centers of cutouts should NOT be inside
        left_cut_center_world = (left_center_x + dx, 0.0, H/2.0)
        right_cut_center_world = (right_center_x + dx, 0.0, H/2.0)
        assert not solid.isInside(left_cut_center_world, tolerance=1e-6), (
            f"Left cutout void check: expected point {left_cut_center_world} not inside solid"
        )
        assert not solid.isInside(right_cut_center_world, tolerance=1e-6), (
            f"Right cutout void check: expected point {right_cut_center_world} not inside solid"
        )
    
        # Material check: a point near origin should still be inside (avoid cutouts)
        test_point = (dx, (W/2.0)*0.9, H/2.0)  # near +Y side, away from centered cutouts in Y
        assert solid.isInside(test_point, tolerance=1e-6), f"Containment: expected point {test_point} inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00999126/gpt_generated.stl')
