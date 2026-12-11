import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        block_l = 80.0   # X length (longer dimension)
        block_w = 40.0   # Y width (shorter dimension)
        block_h = 30.0   # Z height
        hole_d  = 20.0   # hole diameter
        hole_r  = hole_d / 2.0
        slit_w  = 1.0    # slit width in Y (wire-cutter thin)
        # Slit runs from x=0 (center/hole edge) to x=+40 (shorter edge, +X side)
        # Slit length in X = block_l/2 = 40
        slit_l  = block_l / 2.0  # 40mm
    
        # --- Step 1: Base rectangular block ---
        result = cq.Workplane("XY").box(block_l, block_w, block_h)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = block_l * block_w * block_h
        print(f"[Step 1 - Base block] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base block] Expected: {block_l} x {block_w} x {block_h}")
        print(f"[Step 1 - Base block] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base block] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base block] {'PASS' if abs(bb.xlen - block_l) < 0.01 and abs(bb.ylen - block_w) < 0.01 and abs(bb.zlen - block_h) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Circular through-hole at center (midpoint of rectangle) ---
        # The hole is centered at (0,0) on the top face, cut through all
        result = (
            result
            .faces(">Z").workplane()
            .circle(hole_r)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        hole_vol = math.pi * hole_r**2 * block_h
        expected_vol_2 = block_l * block_w * block_h - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Hole] Volume: {vol:.2f} (expected ~{expected_vol_2:.2f})")
        print(f"[Step 2 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Hole] Total faces: {result.faces().size()} (expected: 8 = 6 box + 2 circles)")
        print(f"[Step 2 - Hole] {'PASS' if cyl_faces == 1 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Step 3: Thin slit from center to shorter edge ---
        # The slit starts at the edge of the hole (x=hole_r) and goes to the +X shorter edge (x=block_l/2)
        # It is centered in Y (y=0), slit_w wide, full height
        # We model it as a box cut: length = slit_l - hole_r (from hole edge to block edge),
        # but to ensure it cleanly intersects the hole, we extend it from x=0 to x=block_l/2
        # Slit box: length=slit_l, width=slit_w, height=block_h
        # Positioned so its -X face is at x=0 (center), +X face at x=slit_l=40
        # Center of slit box in X: slit_l/2 = 20, in Y: 0, in Z: 0
    
        slit_cx = slit_l / 2.0   # center X of slit = 20
        slit_cy = 0.0
        slit_cz = 0.0
    
        slit_cutter = (
            cq.Workplane("XY")
            .box(slit_l, slit_w, block_h + 2, centered=True)  # +2 to ensure full cut
            .translate((slit_cx, slit_cy, slit_cz))
        )
    
        result = result.cut(slit_cutter)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        slit_vol_approx = slit_l * slit_w * block_h  # approximate (ignores hole overlap)
        expected_vol_3 = expected_vol_2 - slit_vol_approx
        print(f"[Step 3 - Slit] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Slit] Volume: {vol:.2f} (expected ~{expected_vol_3:.2f}, approx)")
        print(f"[Step 3 - Slit] Total faces: {result.faces().size()}")
        print(f"[Step 3 - Slit] Cylindrical faces: {result.faces('%Cylinder').size()}")
        # Check slit is present: a point inside the slit region should NOT be inside the solid
        slit_test_pt = cq.Vector(30, 0, 0)  # inside slit, away from hole
        is_inside = result.val().isInside(slit_test_pt)
        print(f"[Step 3 - Slit] Point (30,0,0) inside solid: {is_inside} (expected: False — slit cut)")
        print(f"[Step 3 - Slit] {'PASS' if not is_inside else 'MISMATCH: slit not cut properly'}")
    
        # Also check a point in the solid body (not in hole or slit)
        body_test_pt = cq.Vector(0, 15, 0)  # in solid, away from hole and slit
        is_body = result.val().isInside(body_test_pt)
        print(f"[Step 3 - Slit] Point (0,15,0) inside solid: {is_body} (expected: True — solid body)")
        print(f"[Step 3 - Slit] {'PASS' if is_body else 'MISMATCH: body point not inside solid'}")
    
        # --- Final object verification ---
        TOL = 0.5  # tolerance for volume checks (geometry approximations)
        bb = result.val().BoundingBox()
    
        # Bounding box should still match original block
        assert abs(bb.xlen - block_l) < 0.01, f"X length: expected {block_l}, got {bb.xlen}"
        assert abs(bb.ylen - block_w) < 0.01, f"Y width: expected {block_w}, got {bb.ylen}"
        assert abs(bb.zlen - block_h) < 0.01, f"Z height: expected {block_h}, got {bb.zlen}"
    
        # Volume: block - hole - slit (slit partially overlaps hole, so actual > expected_vol_3)
        vol = result.val().Volume()
        # Upper bound: block - hole (no slit)
        vol_upper = block_l * block_w * block_h - math.pi * hole_r**2 * block_h
        # Lower bound: block - hole - full slit (overestimates slit)
        vol_lower = vol_upper - slit_l * slit_w * block_h
        assert vol_lower - TOL < vol < vol_upper + TOL, \
            f"Volume out of expected range [{vol_lower:.2f}, {vol_upper:.2f}], got {vol:.2f}"
    
        # Cylindrical face from hole must still be present
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 1, f"Expected at least 1 cylindrical face (hole), got {cyl_count}"
    
        # Slit region should be empty (not inside solid)
        slit_test_pt = cq.Vector(30, 0, 0)
        assert not result.val().isInside(slit_test_pt), \
            f"Point (30,0,0) should be inside slit (not solid), but isInside returned True"
    
        # Hole region should be empty
        hole_test_pt = cq.Vector(0, 0, 0)
        assert not result.val().isInside(hole_test_pt), \
            f"Point (0,0,0) should be inside hole (not solid), but isInside returned True"
    
        # Solid body region should be present
        body_test_pt = cq.Vector(0, 15, 0)
        assert result.val().isInside(body_test_pt), \
            f"Point (0,15,0) should be inside solid body, but isInside returned False"
    
        # Negative X side of block should also be solid (slit only goes to +X)
        neg_body_pt = cq.Vector(-30, 0, 0)
        assert result.val().isInside(neg_body_pt), \
            f"Point (-30,0,0) should be inside solid body (no slit on -X side), but isInside returned False"
    
        print("\n[Final verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00034100/gpt_generated.stl')
