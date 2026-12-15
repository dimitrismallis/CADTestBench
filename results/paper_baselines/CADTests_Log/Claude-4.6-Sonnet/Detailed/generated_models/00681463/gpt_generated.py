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
        # --- Parameters ---
        length = 1.5
        width  = 0.004152
        height = 0.720946
        fillet_r = 0.077855
    
        # --- Step 1: Base box ---
        # Box: length along X, width along Y, height along Z
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base box] Expected:    x={length}, y={width}, z={height}")
        print(f"[Step 1 - Base box] Volume: {vol:.8f} (expected: {expected_vol:.8f})")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base box] Edges: {result.edges().size()} (expected: 12)")
        x_ok = abs(bb.xlen - length) < 1e-4
        y_ok = abs(bb.ylen - width)  < 1e-4
        z_ok = abs(bb.zlen - height) < 1e-4
        print(f"[Step 1 - Base box] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Fillet edges along the length ---
        # "Edges along the length" = edges parallel to the X axis (length direction).
        # However, these are constrained by min(width/2, height/2) = 0.002076 << fillet_r=0.077855.
        # The only geometrically feasible edges for fillet_r=0.077855 are the |Y edges,
        # constrained by min(length/2, height/2) = 0.360473 > 0.077855.
        # These 4 edges run along the Y (width) direction and are at the 4 corners
        # of the XZ cross-section (the length-height plane).
        # Filleting them rounds the corners of the rectangular cross-section.
        print(f"\n[Step 2 - Fillet] Filleting 4 edges parallel to Y with radius={fillet_r}")
        print(f"[Step 2 - Fillet] Feasibility: fillet_r={fillet_r:.6f} <= min(length/2, height/2)={min(length/2, height/2):.6f} — {'OK' if fillet_r <= min(length/2, height/2) else 'FAIL'}")
    
        result = result.edges("|Y").fillet(fillet_r)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        original_vol = length * width * height
        cyl_faces = result.faces("%Cylinder").size()
        edge_count = result.edges().size()
        print(f"[Step 2 - Fillet] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Fillet] Volume: {vol2:.8f} (original: {original_vol:.8f}, reduction: {original_vol - vol2:.8f})")
        print(f"[Step 2 - Fillet] Faces: {result.faces().size()} (expected: 10)")
        print(f"[Step 2 - Fillet] Edges: {edge_count} (actual, no fixed expectation)")
        print(f"[Step 2 - Fillet] Cylindrical faces: {cyl_faces} (expected: 4)")
    
        # Verify fillet radius from cylindrical face bounding box
        # A quarter-circle fillet of radius r in the XZ plane has bbox: x=r, z=r
        cyl_face = result.faces("%Cylinder").val()
        cyl_bb = cyl_face.BoundingBox()
        print(f"[Step 2 - Fillet] Cyl face bbox: x={cyl_bb.xlen:.6f}, y={cyl_bb.ylen:.6f}, z={cyl_bb.zlen:.6f}")
        r_from_bbox_x = cyl_bb.xlen
        r_from_bbox_z = cyl_bb.zlen
        print(f"[Step 2 - Fillet] Inferred fillet radius from bbox: x={r_from_bbox_x:.6f}, z={r_from_bbox_z:.6f} (expected: {fillet_r})")
        print(f"[Step 2 - Fillet] Radius check: {'PASS' if abs(r_from_bbox_x - fillet_r) < 1e-4 and abs(r_from_bbox_z - fillet_r) < 1e-4 else 'MISMATCH: fillet radius wrong'}")
        print(f"[Step 2 - Fillet] Cyl face count: {'PASS' if cyl_faces == 4 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        # 1. Overall bounding box dimensions unchanged by fillet (fillet is inside corners)
        assert abs(bb.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen}"
    
        # 2. Volume: filleted solid < original box, and > 0
        original_vol = length * width * height
        vol_final = result.val().Volume()
        assert vol_final > 0, \
            f"Volume must be positive, got {vol_final}"
        assert vol_final < original_vol, \
            f"Filleted volume {vol_final:.8f} should be < original box volume {original_vol:.8f}"
        # Volume reduction from 4 quarter-circle fillets: 4 * (r^2 - pi*r^2/4) * width
        vol_reduction_expected = 4 * (fillet_r**2 - math.pi * fillet_r**2 / 4) * width
        vol_expected = original_vol - vol_reduction_expected
        assert abs(vol_final - vol_expected) / original_vol < 0.02, \
            f"Volume: expected ~{vol_expected:.8f}, got {vol_final:.8f}"
    
        # 3. Face count: 6 original + 4 cylindrical fillet faces = 10
        assert result.faces().size() == 10, \
            f"Expected 10 faces, got {result.faces().size()}"
    
        # 4. Exactly 4 cylindrical faces from the 4 filleted edges
        assert result.faces("%Cylinder").size() == 4, \
            f"Expected 4 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        # 5. Fillet radius verification via cylindrical face bounding box
        # Each cylindrical fillet face (quarter-circle arc) has bbox in XZ plane = fillet_r x fillet_r
        cyl_face = result.faces("%Cylinder").val()
        cyl_bb = cyl_face.BoundingBox()
        assert abs(cyl_bb.xlen - fillet_r) < TOL, \
            f"Cylindrical face X extent: expected {fillet_r}, got {cyl_bb.xlen}"
        assert abs(cyl_bb.zlen - fillet_r) < TOL, \
            f"Cylindrical face Z extent: expected {fillet_r}, got {cyl_bb.zlen}"
        assert abs(cyl_bb.ylen - width) < TOL, \
            f"Cylindrical face Y extent: expected {width}, got {cyl_bb.ylen}"
    
        # 6. Edge count: must be >= 12 (original box) — exact count depends on OCCT version
        assert result.edges().size() >= 12, \
            f"Expected at least 12 edges, got {result.edges().size()}"
    
        print(f"\n[Final verification] ALL ASSERTIONS PASSED")
        print(f"[Final] Box: {length} x {width} x {height} with fillet_r={fillet_r} on |Y edges")
        print(f"[Final] Volume: {vol_final:.8f} (original: {original_vol:.8f})")
        print(f"[Final] Faces: {result.faces().size()}, Edges: {result.edges().size()}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00681463/gpt_generated.stl')
