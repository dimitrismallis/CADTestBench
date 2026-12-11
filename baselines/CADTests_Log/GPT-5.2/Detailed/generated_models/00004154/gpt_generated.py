import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided by user)
        L = 0.70588
        W = 0.40809
        H = 0.22059
        R = 0.08
        TOL = 1e-4
    
        # --- Step 1: Create base box (centered at origin by default) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print("[Step 1 - Box] BoundingBox:",
              f"x={bb1.xlen:.5f} (exp {L:.5f}), y={bb1.ylen:.5f} (exp {W:.5f}), z={bb1.zlen:.5f} (exp {H:.5f})")
        print(f"[Step 1 - Box] zmin={bb1.zmin:.5f} (exp {-H/2:.5f}), zmax={bb1.zmax:.5f} (exp {H/2:.5f})")
        print(f"[Step 1 - Box] Volume={s1.Volume():.8f} (exp {L*W*H:.8f})")
        print(f"[Step 1 - Box] Faces={result.faces().size()} (exp 6)")
        print("[Step 1 - Box] " +
              ("PASS" if (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - H) < TOL) else "MISMATCH: dimensions"))
    
        # --- Step 2: Fillet vertical edges (edges parallel to Z) ---
        # Note: This will replace the 4 vertical edges with fillets, creating cylindrical faces.
        result = result.edges("|Z").fillet(R)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        print("[Step 2 - Fillet vertical edges] BoundingBox:",
              f"x={bb2.xlen:.5f} (exp {L:.5f}), y={bb2.ylen:.5f} (exp {W:.5f}), z={bb2.zlen:.5f} (exp {H:.5f})")
        print(f"[Step 2 - Fillet vertical edges] Volume={s2.Volume():.8f} (<= {L*W*H:.8f} expected)")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Fillet vertical edges] Cylindrical faces={cyl_faces} (expect > 0; typically 4)")
        print(f"[Step 2 - Fillet vertical edges] Total faces={result.faces().size()} (expect > 6)")
        print("[Step 2 - Fillet vertical edges] " +
              ("PASS" if (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - H) < TOL and cyl_faces > 0) else "MISMATCH: bbox or missing fillets"))
    
        # --- Step 3: Translate so base is centered at origin (base plane on Z=0, centered in X/Y) ---
        # Since the solid is centered at origin, base is at z=-H/2. Move up by H/2 so zmin=0.
        result = result.translate((0, 0, H / 2.0))
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        c3 = s3.Center()
        print("[Step 3 - Translate to base on origin] BoundingBox:",
              f"x={bb3.xlen:.5f} (exp {L:.5f}), y={bb3.ylen:.5f} (exp {W:.5f}), z={bb3.zlen:.5f} (exp {H:.5f})")
        print(f"[Step 3 - Translate to base on origin] zmin={bb3.zmin:.5f} (exp 0.00000), zmax={bb3.zmax:.5f} (exp {H:.5f})")
        print(f"[Step 3 - Translate to base on origin] Center={c3.toTuple()} (exp approx (0,0,{H/2:.5f}))")
        print("[Step 3 - Translate to base on origin] " +
              ("PASS" if (abs(bb3.zmin - 0.0) < TOL and abs((bb3.xmin + bb3.xmax) / 2.0) < TOL and abs((bb3.ymin + bb3.ymax) / 2.0) < TOL) else "MISMATCH: translation/centering"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions should remain as specified (filleting doesn't change outer bbox).
        assert abs(bb.xlen - L) < 5e-4, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 5e-4, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < 5e-4, f"Z height: expected {H}, got {bb.zlen}"
    
        # Base centered at origin: base plane at z=0 and symmetric about X=0 and Y=0.
        assert abs(bb.zmin - 0.0) < 5e-4, f"Base zmin: expected 0, got {bb.zmin}"
        assert abs((bb.xmin + bb.xmax) / 2.0 - 0.0) < 5e-4, f"Base center X: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0 - 0.0) < 5e-4, f"Base center Y: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
    
        # Fillets: should have cylindrical faces and fewer sharp vertical edges.
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 4, f"Cylindrical faces: expected at least 4 from vertical edge fillets, got {cyl_face_count}"
    
        # Volume sanity: should be less than the original box volume, but not drastically (R is moderate).
        v_box = L * W * H
        v_final = solid.Volume()
        assert v_final < v_box, f"Volume: expected < box volume {v_box}, got {v_final}"
        assert v_final > 0.7 * v_box, f"Volume: expected not too reduced (>70% of {v_box}), got {v_final}"
    
        # Should be a single solid.
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00004154/gpt_generated.stl')
