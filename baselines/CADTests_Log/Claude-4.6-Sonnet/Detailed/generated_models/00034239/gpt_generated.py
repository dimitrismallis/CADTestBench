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
        L = 1.5       # length (X)
        W = 1.2       # width (Y)
        H = 0.15      # height (Z)
    
        large_hole_d = 0.675
        small_hole_d = 0.1968
        small_hole_r = small_hole_d / 2  # 0.0984
        edge_spacing = 0.033
    
        # Small hole centers: spaced 0.033 from left/right edges
        # Left edge at x = -L/2 = -0.75
        # Center of left small hole: x = -L/2 + edge_spacing + small_hole_r
        small_hole_x = L/2 - edge_spacing - small_hole_r
        # Left: -small_hole_x, Right: +small_hole_x
    
        print(f"[Params] L={L}, W={W}, H={H}")
        print(f"[Params] Large hole diameter={large_hole_d}, radius={large_hole_d/2}")
        print(f"[Params] Small hole diameter={small_hole_d}, radius={small_hole_r}")
        print(f"[Params] Small hole X offset from center: ±{small_hole_x:.4f}")
        print(f"[Params] Small hole center from edge: {edge_spacing + small_hole_r:.4f} (spacing={edge_spacing}, radius={small_hole_r})")
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W * H
        face_count = result.faces().size()
        print(f"\n[Step 1 - Base Box] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Base Box] Expected: {L} x {W} x {H}")
        print(f"[Step 1 - Base Box] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Base Box] Faces: {face_count} (expected 6 for a box)")
        print(f"[Step 1 - Base Box] {'PASS' if abs(bb.xlen - L) < 0.001 and abs(bb.ylen - W) < 0.001 and abs(bb.zlen - H) < 0.001 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Base Box] Volume {'PASS' if abs(vol - expected_vol) < 0.001 else 'MISMATCH'}")
    
        # --- Step 2: Large central hole (diameter 0.675, centered at origin) ---
        result = (
            result
            .faces(">Z").workplane()
            .hole(large_hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        large_hole_vol = math.pi * (large_hole_d / 2) ** 2 * H
        expected_vol_step2 = L * W * H - large_hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Large Hole] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Large Hole] Volume: {vol:.6f}, Expected: {expected_vol_step2:.6f}")
        print(f"[Step 2 - Large Hole] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 2 - Large Hole] Volume {'PASS' if abs(vol - expected_vol_step2) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Large Hole] Cyl faces {'PASS' if cyl_faces == 1 else 'MISMATCH'}")
    
        # --- Step 3: Two small holes on left and right ---
        # Left hole center: (-small_hole_x, 0), Right hole center: (+small_hole_x, 0)
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(-small_hole_x, 0), (small_hole_x, 0)])
            .hole(small_hole_d)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        small_hole_vol_each = math.pi * (small_hole_d / 2) ** 2 * H
        expected_vol_step3 = expected_vol_step2 - 2 * small_hole_vol_each
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 3 - Small Holes] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 3 - Small Holes] Volume: {vol:.6f}, Expected: {expected_vol_step3:.6f}")
        print(f"[Step 3 - Small Holes] Cylindrical faces: {cyl_faces} (expected 3: 1 large + 2 small)")
        print(f"[Step 3 - Small Holes] Volume {'PASS' if abs(vol - expected_vol_step3) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Small Holes] Cyl faces {'PASS' if cyl_faces == 3 else 'MISMATCH'}")
    
        # Verify small hole positions by checking if points inside holes are NOT inside solid
        shape = result.val()
        left_hole_center = (-small_hole_x, 0, 0)
        right_hole_center = (small_hole_x, 0, 0)
        large_hole_center = (0, 0, 0)
        print(f"[Step 3 - Small Holes] Left hole center at x={-small_hole_x:.4f} (from left edge: {L/2 - small_hole_x:.4f}, expected: {edge_spacing + small_hole_r:.4f})")
        print(f"[Step 3 - Small Holes] Right hole center at x={small_hole_x:.4f} (from right edge: {L/2 - small_hole_x:.4f}, expected: {edge_spacing + small_hole_r:.4f})")
        print(f"[Step 3 - Small Holes] Point at large hole center inside solid: {shape.isInside(large_hole_center)} (expected False)")
        print(f"[Step 3 - Small Holes] Point at left hole center inside solid: {shape.isInside(left_hole_center)} (expected False)")
        print(f"[Step 3 - Small Holes] Point at right hole center inside solid: {shape.isInside(right_hole_center)} (expected False)")
        # A point between large hole and small hole should be inside
        mid_point = ((-small_hole_x + (-large_hole_d/2)) / 2, 0, 0)
        print(f"[Step 3 - Small Holes] Point between holes at x={mid_point[0]:.4f} inside solid: {shape.isInside(mid_point)} (expected True)")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z length: expected {H}, got {bb.zlen}"
    
        # Volume
        large_hole_vol = math.pi * (large_hole_d / 2) ** 2 * H
        small_hole_vol_each = math.pi * (small_hole_d / 2) ** 2 * H
        expected_final_vol = L * W * H - large_hole_vol - 2 * small_hole_vol_each
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected {expected_final_vol:.6f}, got {actual_vol:.6f}"
    
        # Cylindrical faces: 1 large + 2 small = 3
        assert result.faces("%Cylinder").size() == 3, \
            f"Cylindrical faces: expected 3, got {result.faces('%Cylinder').size()}"
    
        # Holes are through (points at hole centers are outside solid)
        shape = result.val()
        assert not shape.isInside((0, 0, 0)), "Large hole center should be outside solid"
        assert not shape.isInside((-small_hole_x, 0, 0)), "Left small hole center should be outside solid"
        assert not shape.isInside((small_hole_x, 0, 0)), "Right small hole center should be outside solid"
    
        # Solid material exists between holes
        assert shape.isInside(((-small_hole_x - large_hole_d/2) / 2, 0, 0)), \
            "Material should exist between left small hole and large hole"
    
        # Small hole positions: distance from edge
        left_hole_from_left_edge = L/2 - small_hole_x
        right_hole_from_right_edge = L/2 - small_hole_x
        assert abs(left_hole_from_left_edge - (edge_spacing + small_hole_r)) < TOL, \
            f"Left hole edge distance: expected {edge_spacing + small_hole_r:.4f}, got {left_hole_from_left_edge:.4f}"
        assert abs(right_hole_from_right_edge - (edge_spacing + small_hole_r)) < TOL, \
            f"Right hole edge distance: expected {edge_spacing + small_hole_r:.4f}, got {right_hole_from_right_edge:.4f}"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"[Final Verification] BBox: {bb.xlen:.4f} x {bb.ylen:.4f} x {bb.zlen:.4f}")
        print(f"[Final Verification] Volume: {actual_vol:.6f} (expected {expected_final_vol:.6f})")
        print(f"[Final Verification] Cylindrical faces: {result.faces('%Cylinder').size()}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00034239/gpt_generated.stl')
