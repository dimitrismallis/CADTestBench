import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def _bb_info(shape):
        bb = shape.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen)
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (given) ---
        L = 0.058594
        W = 0.75
        H = 0.216797
        r_req = H - 0.1875  # requested fillet radius = 0.029297
        TOL = 1e-6
    
        # Kernel robustness epsilon (keep away from exact half-thickness)
        eps = 1e-5
    
        # Practical max radius for a corner involving L and W in plan-view
        r_max = min(L / 2.0 - eps, W / 2.0 - eps)
        r_use = min(r_req, r_max)
    
        # --- Step 1: Base rectangular solid (extrude rectangle) ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1, (xlen1, ylen1, zlen1) = _bb_info(solid1)
        print(f"[Step 1 - Base extrude] L={L:.6f}, W={W:.6f}, H={H:.6f}")
        print(f"[Step 1 - Base extrude] Solid BB: x={xlen1:.6f}, y={ylen1:.6f}, z={zlen1:.6f}")
        print(f"[Step 1 - Base extrude] Volume: {solid1.Volume():.10f} (expected: {L*W*H:.10f})")
        print(f"[Step 1 - Base extrude] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base extrude] PASS={abs(xlen1-L)<TOL and abs(ylen1-W)<TOL and abs(zlen1-H)<TOL}")
    
        # --- Step 2: Select the two vertical edges on +Y side and fillet them ---
        # Candidate edges: vertical edges that are also at maximum Y.
        cand = result.edges("|Z").edges(">Y")
        cand_count = cand.size()
    
        # --- Debug: Step 2 (pre-fillet selection + radius sanity) ---
        print(f"[Step 2 - Pre-fillet] Requested radius r_req={r_req:.6f}")
        print(f"[Step 2 - Pre-fillet] Computed r_max={r_max:.6f}, using r_use={r_use:.6f}")
        print(f"[Step 2 - Pre-fillet] Candidate vertical edges at +Y: {cand_count} (expected 2)")
        print(f"[Step 2 - Pre-fillet] PASS={cand_count==2 and r_use>0}")
    
        # Apply fillet
        result = cand.fillet(r_use)
    
        # --- Debug: Step 2 (post-fillet) ---
        solid2 = result.val()
        bb2, (xlen2, ylen2, zlen2) = _bb_info(solid2)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Post-fillet] Solid BB: x={xlen2:.6f}, y={ylen2:.6f}, z={zlen2:.6f} (expected unchanged)")
        print(f"[Step 2 - Post-fillet] Volume: {solid2.Volume():.10f} (expected < {L*W*H:.10f})")
        print(f"[Step 2 - Post-fillet] Cylindrical faces: {cyl_faces} (expected 2)")
        print(f"[Step 2 - Post-fillet] PASS={abs(xlen2-L)<TOL and abs(ylen2-W)<TOL and abs(zlen2-H)<TOL and cyl_faces==2}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Ensure rounded corners exist
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 2, f"Cylindrical faces: expected 2, got {cyl_face_count}"
    
        # Volume sanity
        full_vol = L * W * H
        vol = solid.Volume()
        assert vol < full_vol, f"Volume should be less than full prism {full_vol}, got {vol}"
        assert vol > 0.8 * full_vol, f"Volume too small; expected > {0.8*full_vol}, got {vol}"
    
        # Radius sanity: we should be very close to requested unless limited by geometry
        assert r_use > 0, f"Used fillet radius must be >0, got {r_use}"
        assert r_use <= r_req + 1e-12, f"Used radius should not exceed requested; r_use={r_use}, r_req={r_req}"
        assert r_use <= (L/2.0), f"Used radius must be <= L/2; r_use={r_use}, L/2={L/2.0}"
    
        # Placement expectations (centered in X/Y; z from 0..H)
        assert abs(bb.xmin + bb.xmax) < 1e-6, f"Expected centered in X; xmin={bb.xmin}, xmax={bb.xmax}"
        assert abs(bb.ymin + bb.ymax) < 1e-6, f"Expected centered in Y; ymin={bb.ymin}, ymax={bb.ymax}"
        assert abs(bb.zmin - 0.0) < 1e-6, f"Expected zmin=0; got {bb.zmin}"
        assert abs(bb.zmax - H) < 1e-6, f"Expected zmax={H}; got {bb.zmax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997681/gpt_generated.stl')
