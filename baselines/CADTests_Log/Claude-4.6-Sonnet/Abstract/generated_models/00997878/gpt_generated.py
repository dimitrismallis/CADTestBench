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
        W = 120.0   # outer width
        H = 60.0    # outer height (W = 2H)
        D = H / 4   # extrusion depth = 15
    
        hole_w = 5 * W / 12   # each hole width = 50
        hole_h = 7 * H / 10   # each hole height = 42
        fillet_r = 3.0         # rounded corner radius
    
        # Gap calculations:
        # Two holes total width = 2 * hole_w = 100
        # Remaining = W - 2*hole_w = 20, split into 3 equal gaps
        gap = (W - 2 * hole_w) / 3   # ~6.667
    
        # Hole centers X positions (symmetric about x=0):
        hole_cx_left  = -W/2 + gap + hole_w/2
        hole_cx_right =  W/2 - gap - hole_w/2
    
        # Hole center Y (centered vertically):
        hole_cy = 0.0
    
        print(f"[Params] W={W}, H={H}, D={D}")
        print(f"[Params] hole_w={hole_w:.4f}, hole_h={hole_h:.4f}, fillet_r={fillet_r}")
        print(f"[Params] gap={gap:.4f}")
        print(f"[Params] hole_cx_left={hole_cx_left:.4f}, hole_cx_right={hole_cx_right:.4f}")
    
        # Volume calculations
        solid_vol = W * H * D                    # 108000
        hole_vol_rect = 2 * hole_w * hole_h * D  # 63000
        expected_vol_no_fillet = solid_vol - hole_vol_rect  # 45000
        print(f"[Params] solid_vol={solid_vol:.2f}, hole_vol_rect={hole_vol_rect:.2f}")
        print(f"[Params] expected_vol_no_fillet={expected_vol_no_fillet:.2f}")
    
        # --- Step 1: Create the main outer block ---
        main_block = cq.Workplane("XY").box(W, H, D)
    
        # --- Debug: Step 1 ---
        bb = main_block.val().BoundingBox()
        print(f"[Step 1 - Main block] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Main block] Volume: {main_block.val().Volume():.2f} (expected {solid_vol:.2f})")
        print(f"[Step 1 - Main block] {'PASS' if abs(main_block.val().Volume() - solid_vol) < 1 else 'MISMATCH'}")
    
        # --- Step 2: Create rounded-corner hole cutters ---
        # Each hole cutter is a box with filleted vertical edges
        # We make them slightly taller than D to ensure clean boolean cut
    
        def make_rounded_hole(cx, cy, hw, hh, depth, r):
            """Create a rounded-rectangle prism for cutting."""
            hole = (
                cq.Workplane("XY")
                .center(cx, cy)
                .box(hw, hh, depth + 2, centered=True)  # +2 to ensure full cut-through
                .edges("|Z")
                .fillet(r)
            )
            return hole
    
        left_hole_cutter = make_rounded_hole(hole_cx_left, hole_cy, hole_w, hole_h, D, fillet_r)
        right_hole_cutter = make_rounded_hole(hole_cx_right, hole_cy, hole_w, hole_h, D, fillet_r)
    
        # --- Debug: Step 2 ---
        bb_lh = left_hole_cutter.val().BoundingBox()
        print(f"[Step 2 - Left hole cutter] BoundingBox: x={bb_lh.xlen:.2f}, y={bb_lh.ylen:.2f}, z={bb_lh.zlen:.2f}")
        print(f"[Step 2 - Left hole cutter] Expected: {hole_w} x {hole_h} x {D+2}")
        print(f"[Step 2 - Left hole cutter] Volume: {left_hole_cutter.val().Volume():.2f}")
        cyl_lh = left_hole_cutter.faces("%Cylinder").size()
        print(f"[Step 2 - Left hole cutter] Cylindrical faces: {cyl_lh} (expected 4 for 4 rounded corners)")
        print(f"[Step 2 - Left hole cutter] {'PASS' if cyl_lh == 4 else 'MISMATCH - cylindrical face count'}")
    
        bb_rh = right_hole_cutter.val().BoundingBox()
        print(f"[Step 2 - Right hole cutter] BoundingBox: x={bb_rh.xlen:.2f}, y={bb_rh.ylen:.2f}, z={bb_rh.zlen:.2f}")
        print(f"[Step 2 - Right hole cutter] Volume: {right_hole_cutter.val().Volume():.2f}")
    
        # --- Step 3: Cut the holes from the main block ---
        result = main_block.cut(left_hole_cutter).cut(right_hole_cutter)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # Expected volume: solid - 2 * rounded_rect_hole_vol
        # Rounded rect vol = (hw * hh - 4*(r^2 - pi*r^2/4)) * depth
        corner_area_removed = 4 * (fillet_r**2 - math.pi * fillet_r**2 / 4)
        rounded_hole_area = hole_w * hole_h - corner_area_removed
        expected_vol_filleted = solid_vol - 2 * rounded_hole_area * D
        print(f"[Step 3 - Cut holes] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Cut holes] Volume: {vol:.2f}")
        print(f"[Step 3 - Cut holes] Expected volume (approx): {expected_vol_filleted:.2f}")
        print(f"[Step 3 - Cut holes] Faces: {result.faces().size()}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Cut holes] Cylindrical faces: {cyl_faces} (expected 8: 4 per hole)")
        bbox_ok = (abs(bb.xlen - W) < 0.1 and abs(bb.ylen - H) < 0.1 and abs(bb.zlen - D) < 0.1)
        print(f"[Step 3 - Cut holes] BBox {'PASS' if bbox_ok else 'MISMATCH'}")
        vol_ok = abs(vol - expected_vol_filleted) / expected_vol_filleted < 0.01
        print(f"[Step 3 - Cut holes] Volume {'PASS' if vol_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.5
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb.xlen - W) < TOL, f"X dimension: expected {W}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - H) < TOL, f"Y dimension: expected {H}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - D) < TOL, f"Z dimension: expected {D}, got {bb.zlen:.4f}"
    
        # Volume checks:
        # - Must be positive
        # - Must be less than solid block (holes remove material)
        # - Must be greater than solid minus rectangular holes (rounded corners remove less than full rect)
        assert vol > 0, f"Volume must be positive, got {vol:.2f}"
        assert vol < solid_vol, \
            f"Volume must be less than solid block {solid_vol:.2f}, got {vol:.2f}"
        # Rounded holes remove LESS material than full rectangular holes
        # (corners are rounded inward, so less is cut)
        assert vol > expected_vol_no_fillet, \
            f"Rounded-hole volume {vol:.2f} should be > rectangular-hole volume {expected_vol_no_fillet:.2f} (rounded corners cut less)"
        # Sanity: not more than solid
        assert vol < solid_vol * 0.99, \
            f"Volume {vol:.2f} should be meaningfully less than solid {solid_vol:.2f}"
    
        # Check two holes exist by probing points inside expected hole locations
        solid_shape = result.val()
        # Points well inside each hole (away from rounded corners), at mid-depth
        left_hole_point = (hole_cx_left, 0.0, D/2)
        right_hole_point = (hole_cx_right, 0.0, D/2)
        assert not solid_shape.isInside(left_hole_point), \
            f"Left hole point {left_hole_point} should be outside solid (inside hole)"
        assert not solid_shape.isInside(right_hole_point), \
            f"Right hole point {right_hole_point} should be outside solid (inside hole)"
    
        # Check that wall material IS inside the solid
        middle_wall_point = (0.0, 0.0, D/2)
        assert solid_shape.isInside(middle_wall_point), \
            f"Middle wall point {middle_wall_point} should be inside solid"
    
        left_wall_point = (-W/2 + gap/2, 0.0, D/2)
        assert solid_shape.isInside(left_wall_point), \
            f"Left wall point {left_wall_point} should be inside solid"
    
        right_wall_point = (W/2 - gap/2, 0.0, D/2)
        assert solid_shape.isInside(right_wall_point), \
            f"Right wall point {right_wall_point} should be inside solid"
    
        # Top wall material (above holes)
        top_wall_point = (hole_cx_left, H/2 - (H - hole_h)/4, D/2)
        assert solid_shape.isInside(top_wall_point), \
            f"Top wall point {top_wall_point} should be inside solid"
    
        # Check cylindrical faces exist (from rounded corners) - exactly 8 (4 per hole)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 8, \
            f"Expected 8 cylindrical faces (4 rounded corners × 2 holes), got {cyl_count}"
    
        # Check symmetry: center of mass should be at x≈0, y≈0, z≈D/2
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X should be ~0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"Center of mass Y should be ~0, got {com.y:.4f}"
        assert abs(com.z - D/2) < TOL, f"Center of mass Z should be ~{D/2}, got {com.z:.4f}"
    
        # Check design ratios
        assert abs(W - 2*H) < TOL, f"Width should be 2x height: W={W}, H={H}"
        assert abs(hole_w - 5*W/12) < TOL, f"Hole width should be 5W/12={5*W/12:.2f}, got {hole_w:.2f}"
        assert abs(hole_h - 7*H/10) < TOL, f"Hole height should be 7H/10={7*H/10:.2f}, got {hole_h:.2f}"
        assert abs(D - H/4) < TOL, f"Depth should be H/4={H/4:.2f}, got {D:.2f}"
    
        # Volume close to expected (within 1%)
        assert abs(vol - expected_vol_filleted) / expected_vol_filleted < 0.01, \
            f"Volume {vol:.2f} not close to expected {expected_vol_filleted:.2f}"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997878/gpt_generated.stl')
