import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        w1, h1 = 80.0, 20.0   # base step width/height
        w2, h2 = 50.0, 15.0   # second step width/height
        w3, h3 = 30.0, 10.0   # third step width/height
        depth = 40.0          # desired total extrusion depth (Y)
    
        total_h = h1 + h2 + h3
    
        # Basic parameter validity
        assert w1 > w2 > w3, "Step widths must be strictly decreasing (w1>w2>w3)"
        assert all(v > 0 for v in [w1, w2, w3, h1, h2, h3, depth]), "All dimensions must be positive"
    
        # Half-widths
        a = w1 / 2.0
        b = w2 / 2.0
        c = w3 / 2.0
    
        # --- Step 1: Create the closed 2D stepped side profile as a single wire on XZ plane ---
        pts = [
            (-a, 0.0),
            ( a, 0.0),
            ( a, h1),
            ( b, h1),
            ( b, h1 + h2),
            ( c, h1 + h2),
            ( c, total_h),
            (-c, total_h),
            (-c, h1 + h2),
            (-b, h1 + h2),
            (-b, h1),
            (-a, h1),
            (-a, 0.0),
        ]
    
        profile = cq.Workplane("XZ").moveTo(pts[0][0], pts[0][1])
        for x, z in pts[1:]:
            profile = profile.lineTo(x, z)
        profile = profile.close()
    
        # --- Debug: Step 1 ---
        wire = profile.val()
        bb1 = wire.BoundingBox()
        print("[Step 1 - 2D profile] Wire type:", type(wire))
        print(f"[Step 1 - 2D profile] BoundingBox (wire): xlen={bb1.xlen:.2f}, ylen={bb1.ylen:.2f}, zlen={bb1.zlen:.2f}")
        print(f"[Step 1 - 2D profile] Expected: xlen={w1:.2f}, zlen={total_h:.2f}, ylen~0")
        print(f"[Step 1 - 2D profile] Edges in wire: {profile.edges().size()} (expected: 12)")
        print(f"[Step 1 - 2D profile] PASS dims? "
              f"{'PASS' if abs(bb1.xlen - w1) < 1e-6 and abs(bb1.zlen - total_h) < 1e-6 else 'MISMATCH'}")
    
        # --- Step 2: Extrude into a 3D solid, centered about the sketch plane ---
        per_side = depth / 2.0
        result = profile.extrude(per_side, both=True)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        vol2 = solid.Volume()
    
        A1, A2, A3 = w1 * h1, w2 * h2, w3 * h3
        Atot = A1 + A2 + A3
        # centroid Z of each rectangle in the stacked arrangement:
        z1 = h1 / 2.0
        z2 = h1 + h2 / 2.0
        z3 = h1 + h2 + h3 / 2.0
        expected_cz = (A1 * z1 + A2 * z2 + A3 * z3) / Atot
    
        expected_vol = Atot * depth
        cen2 = solid.Center()
    
        print(f"[Step 2 - Extrude] per_side={per_side:.2f} with both=True (expected total depth={depth:.2f})")
        print(f"[Step 2 - Extrude] BoundingBox: xlen={bb2.xlen:.2f}, ylen={bb2.ylen:.2f}, zlen={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected BB: xlen={w1:.2f}, ylen={depth:.2f}, zlen={total_h:.2f}")
        print(f"[Step 2 - Extrude] Center: x={cen2.x:.3f}, y={cen2.y:.3f}, z={cen2.z:.3f}")
        print(f"[Step 2 - Extrude] Expected center: x~0, y~0, z~{expected_cz:.3f} (area-weighted centroid)")
        print(f"[Step 2 - Extrude] Volume: {vol2:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 14)")
        print(f"[Step 2 - Extrude] PASS dims/vol? "
              f"{'PASS' if abs(bb2.xlen - w1) < 1e-6 and abs(bb2.ylen - depth) < 1e-6 and abs(bb2.zlen - total_h) < 1e-6 and abs(vol2-expected_vol)/expected_vol < 1e-6 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        bb = result.val().BoundingBox()
    
        assert abs(bb.xlen - w1) < TOL, f"Overall X size: expected {w1}, got {bb.xlen}"
        assert abs(bb.ylen - depth) < TOL, f"Overall Y size (depth): expected {depth}, got {bb.ylen}"
        assert abs(bb.zlen - total_h) < TOL, f"Overall Z size: expected {total_h}, got {bb.zlen}"
    
        cen = result.val().Center()
        assert abs(cen.x) < TOL, f"Center X: expected ~0, got {cen.x}"
        assert abs(cen.y) < TOL, f"Center Y: expected ~0 (centered extrusion), got {cen.y}"
    
        # Correct Z centroid (not mid-height)
        A1, A2, A3 = w1 * h1, w2 * h2, w3 * h3
        Atot = A1 + A2 + A3
        z1 = h1 / 2.0
        z2 = h1 + h2 / 2.0
        z3 = h1 + h2 + h3 / 2.0
        expected_cz = (A1 * z1 + A2 * z2 + A3 * z3) / Atot
        assert abs(cen.z - expected_cz) < 1e-6, f"Center Z: expected {expected_cz}, got {cen.z}"
    
        expected_vol = Atot * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # All faces planar for this prismatic stepped pedestal
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"All faces should be planar: planar={result.faces('%Plane').size()}, total={result.faces().size()}"
        )
    
        # Face count: 12 side faces (one per profile edge) + 2 caps
        expected_faces = 12 + 2
        assert result.faces().size() == expected_faces, f"Faces: expected {expected_faces}, got {result.faces().size()}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00682075/gpt_generated.stl')
