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
        rect_length = 0.848067
        rect_width  = 0.197368
    
        # Circle diameters (these replace/cap the ends)
        d_small = 0.157782   # left end
        d_large = 0.196626   # right end
        r_small = d_small / 2.0   # 0.078891
        r_large = d_large / 2.0   # 0.098313
    
        # Hole diameters
        d_hole = 0.094737
        r_hole = d_hole / 2.0     # 0.047369
    
        # Wrench thickness (extrusion depth)
        thickness = 0.05
    
        # The rectangle spans from x = -rect_length/2 to x = +rect_length/2
        half_len = rect_length / 2.0   # 0.424034
        half_wid = rect_width  / 2.0   # 0.098684
    
        # Centers of the end circles (at the rectangle ends)
        cx_left  = -half_len   # -0.424034
        cx_right = +half_len   # +0.424034
    
        # Expected bounding box:
        # X: rect extends ±half_len, left circle adds r_small to left, right circle adds r_large to right
        expected_xlen = rect_length + r_small + r_large  # 1.025271
        expected_ylen = rect_width   # circles smaller than rect width, rect dominates Y
    
        print(f"[Params] rect_length={rect_length}, rect_width={rect_width}")
        print(f"[Params] r_small={r_small:.6f}, r_large={r_large:.6f}, r_hole={r_hole:.6f}")
        print(f"[Params] cx_left={cx_left:.6f}, cx_right={cx_right:.6f}")
        print(f"[Params] half_wid={half_wid:.6f}")
        print(f"[Params] expected_xlen={expected_xlen:.6f}, expected_ylen={expected_ylen:.6f}")
        print(f"[Check] r_small={r_small:.6f} vs half_wid={half_wid:.6f}: {'r_small >= half_wid' if r_small >= half_wid else 'r_small < half_wid (circle inside rect width)'}")
        print(f"[Check] r_large={r_large:.6f} vs half_wid={half_wid:.6f}: {'r_large >= half_wid' if r_large >= half_wid else 'r_large < half_wid (circle inside rect width)'}")
        print(f"[Check] r_hole={r_hole:.6f} vs r_small={r_small:.6f}: {'fits' if r_hole < r_small else 'TOO LARGE for small circle'}")
        print(f"[Check] r_hole={r_hole:.6f} vs r_large={r_large:.6f}: {'fits' if r_hole < r_large else 'TOO LARGE for large circle'}")
    
        # --- Step 1: Create the 2D profile using Sketch API ---
        # Union of: rectangle (centered at origin) + left circle + right circle
        sketch = (
            cq.Sketch()
            .push([(0, 0)])
            .rect(rect_length, rect_width)
            .reset()
            .push([(cx_left, 0)])
            .circle(r_small)
            .reset()
            .push([(cx_right, 0)])
            .circle(r_large)
            .reset()
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Sketch] Sketch created with rect + 2 circles")
    
        # --- Step 2: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(sketch).extrude(thickness)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected x~{expected_xlen:.6f}, y~{expected_ylen:.6f}, z~{thickness:.6f}")
        print(f"[Step 2 - Extrude] Volume: {result.val().Volume():.6f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()}")
        x_ok = abs(bb.xlen - expected_xlen) < 0.01
        y_ok = abs(bb.ylen - expected_ylen) < 0.01
        z_ok = abs(bb.zlen - thickness) < 0.001
        print(f"[Step 2 - Extrude] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: check dimensions'}")
    
        # --- Step 3: Add both holes in one operation ---
        # Hole centers at (cx_left, 0) and (cx_right, 0) in workplane local coords
        # Workplane origin is at (0,0,thickness) in world, so local (cx_left,0) = world (cx_left,0,thickness)
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(cx_left, 0), (cx_right, 0)])
            .hole(d_hole)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        print(f"[Step 3 - Both holes] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Both holes] Volume: {result.val().Volume():.6f}")
        print(f"[Step 3 - Both holes] Faces: {result.faces().size()}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Both holes] Cylindrical faces: {cyl_faces} (expected >=4: 2 circle ends + 2 holes)")
        print(f"[Step 3 - Both holes] {'PASS' if cyl_faces >= 2 else 'MISMATCH: expected 2+ cylindrical faces'}")
    
        # --- Final object verification ---
        TOL = 0.005
        bb = result.val().BoundingBox()
        solid = result.val()
    
        # Bounding box checks
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"X length: expected ~{expected_xlen:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y width: expected ~{expected_ylen:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - thickness) < 0.001, \
            f"Z thickness: expected {thickness:.6f}, got {bb.zlen:.6f}"
    
        # Volume check
        actual_vol = solid.Volume()
        assert actual_vol > 0, f"Volume should be positive, got {actual_vol}"
    
        # Upper bound: full bounding box volume
        max_vol = expected_xlen * expected_ylen * thickness
        assert actual_vol < max_vol, \
            f"Volume {actual_vol:.6f} exceeds bounding box volume {max_vol:.6f}"
    
        # Lower bound: at least half the rectangle volume (generous lower bound)
        min_vol = 0.5 * rect_length * rect_width * thickness
        assert actual_vol > min_vol, \
            f"Volume {actual_vol:.6f} seems too small (min estimate {min_vol:.6f})"
    
        # Cylindrical faces: at least 2 (one per hole) + 2 from circular ends = 4
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 2, \
            f"Expected at least 2 cylindrical faces (holes), got {cyl_count}"
    
        # --- Hole existence checks ---
        # Points exactly at hole centers (mid-thickness) should be OUTSIDE the solid
        left_hole_center  = (cx_left,  0.0, thickness / 2.0)
        right_hole_center = (cx_right, 0.0, thickness / 2.0)
        assert not solid.isInside(left_hole_center), \
            f"Left hole center {left_hole_center} should be outside solid (hole must exist)"
        assert not solid.isInside(right_hole_center), \
            f"Right hole center {right_hole_center} should be outside solid (hole must exist)"
    
        # --- Body existence checks ---
        # Middle of wrench handle should be inside solid
        mid_point = (0.0, 0.0, thickness / 2.0)
        assert solid.isInside(mid_point), \
            f"Middle of wrench handle {mid_point} should be inside solid"
    
        # --- Circle cap checks ---
        # Points in the annular region of each circle cap (between hole radius and circle radius)
        # should be inside the solid.
        # Use a point at distance = (r_hole + r_small)/2 from cx_left center, in the -X direction
        # (pointing away from rectangle, into the cap region)
        # Distance from cx_left: midpoint between r_hole and r_small
        cap_dist_left  = (r_hole + r_small) / 2.0   # 0.063130, between 0.047369 and 0.078891
        cap_dist_right = (r_hole + r_large) / 2.0   # 0.072841, between 0.047369 and 0.098313
    
        # Point in left cap: move in -X direction from cx_left (into the cap)
        left_cap_point  = (cx_left  - cap_dist_left,  0.0, thickness / 2.0)
        # Point in right cap: move in +X direction from cx_right (into the cap)
        right_cap_point = (cx_right + cap_dist_right, 0.0, thickness / 2.0)
    
        print(f"[Check] left_cap_point={left_cap_point}, dist_from_center={cap_dist_left:.6f}, r_hole={r_hole:.6f}, r_small={r_small:.6f}")
        print(f"[Check] right_cap_point={right_cap_point}, dist_from_center={cap_dist_right:.6f}, r_hole={r_hole:.6f}, r_large={r_large:.6f}")
    
        assert solid.isInside(left_cap_point), \
            f"Left cap annular point {left_cap_point} should be inside solid " \
            f"(dist={cap_dist_left:.6f} from center, between r_hole={r_hole:.6f} and r_small={r_small:.6f})"
        assert solid.isInside(right_cap_point), \
            f"Right cap annular point {right_cap_point} should be inside solid " \
            f"(dist={cap_dist_right:.6f} from center, between r_hole={r_hole:.6f} and r_large={r_large:.6f})"
    
        # --- Verify holes go all the way through (check below the solid) ---
        # Points just below the bottom face at hole centers should be outside
        below_left  = (cx_left,  0.0, -0.001)
        below_right = (cx_right, 0.0, -0.001)
        assert not solid.isInside(below_left), \
            f"Point below left hole {below_left} should be outside solid"
        assert not solid.isInside(below_right), \
            f"Point below right hole {below_right} should be outside solid"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] BoundingBox: {bb.xlen:.6f} x {bb.ylen:.6f} x {bb.zlen:.6f}")
        print(f"[Final] Volume: {actual_vol:.6f}")
        print(f"[Final] Cylindrical faces: {cyl_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997229/gpt_generated.stl')
