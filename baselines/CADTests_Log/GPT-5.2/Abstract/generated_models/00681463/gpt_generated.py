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
        # Parameters
        L = 80.0   # overall length in X
        W = 50.0   # overall width in Y
        H = 12.0   # extrusion height in Z
        R = 8.0    # corner round radius (created via 2D offset)
        top_edge_r = 1.5  # small 3D fillet on top perimeter
    
        TOL = 1e-2
    
        def make_profile() -> cq.Workplane:
            # Make an "inner" rectangle and offset outward by R with arc joins to form a rounded rectangle.
            inner_L = L - 2 * R
            inner_W = W - 2 * R
            return cq.Workplane("XY").rect(inner_L, inner_W).offset2D(R, kind="arc")
    
        # --- Step 1: Create and inspect 2D rounded-rectangle profile (via probe extrude) ---
        profile_for_probe = make_profile()
        probe = profile_for_probe.extrude(0.1)
    
        # --- Debug: Step 1 ---
        bb = probe.val().BoundingBox()
        print(f"[Step 1 - 2D rounded-rect via offset2D] Probe BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - 2D rounded-rect via offset2D] Expected: x={L:.2f}, y={W:.2f}, z=0.10")
        print(f"[Step 1 - 2D rounded-rect via offset2D] Probe Faces: {probe.faces().size()} (informational; may be >6 due to split faces)")
        print(f"[Step 1 - 2D rounded-rect via offset2D] Probe Cylindrical faces: {probe.faces('%Cylinder').size()} (expected: 4)")
        print(
            f"[Step 1 - 2D rounded-rect via offset2D] "
            f"{'PASS' if abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - 0.1) < 1e-3 else 'MISMATCH: extents not as expected'}"
        )
    
        # --- Step 2: Extrude to 3D solid (rebuild profile so wires are present) ---
        profile = make_profile()
        result = profile.extrude(H)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={L:.2f}, y={W:.2f}, z={H:.2f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}")
        print(f"[Step 2 - Extrude] Faces total: {result.faces().size()}")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: >=2)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 4)")
        print(
            f"[Step 2 - Extrude] "
            f"{'PASS' if abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL else 'MISMATCH: overall dimensions wrong'}"
        )
    
        # --- Step 3: Fillet top perimeter edges (3D fillet) ---
        result2 = result.faces(">Z").edges().fillet(top_edge_r)
    
        # --- Debug: Step 3 ---
        bb = result2.val().BoundingBox()
        vol2 = result2.val().Volume()
        print(f"[Step 3 - Top edge fillet] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Top edge fillet] Expected bbox unchanged: x={L:.2f}, y={W:.2f}, z={H:.2f}")
        print(f"[Step 3 - Top edge fillet] Volume: {vol2:.2f} (should be < Step 2 volume {vol:.2f})")
        print(f"[Step 3 - Top edge fillet] Cylindrical faces: {result2.faces('%Cylinder').size()} (expected: >=4)")
        print(
            f"[Step 3 - Top edge fillet] "
            f"{'PASS' if abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL and vol2 < vol else 'MISMATCH: bbox changed or volume not reduced'}"
        )
    
        # --- Final object verification ---
        final = result2
        bb = final.val().BoundingBox()
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Centered about origin
        c = final.val().Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z) < 1e-6, (
            f"Center: expected (0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        # Top and bottom faces should be unique
        assert final.faces(">Z").size() == 1, f"Top face count: expected 1, got {final.faces('>Z').size()}"
        assert final.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {final.faces('<Z').size()}"
    
        # Rounded corners should create cylindrical faces (at least 4; top fillet may add more)
        cyl_count = final.faces("%Cylinder").size()
        assert cyl_count >= 4, f"Cylindrical face count: expected >=4, got {cyl_count}"
    
        # Volume sanity
        sharp_vol = L * W * H
        final_vol = final.val().Volume()
        assert final_vol < sharp_vol, f"Volume: expected < sharp box vol {sharp_vol}, got {final_vol}"
        assert final_vol > 0.6 * sharp_vol, f"Volume: expected > {0.6*sharp_vol}, got {final_vol}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00681463/gpt_generated.stl')
