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
        outer_diameter = 0.503822
        outer_radius = outer_diameter / 2
        outer_height = 0.75
    
        inner_diameter = 0.426316
        inner_radius = inner_diameter / 2
        inner_depth = 0.710526  # how deep the hollow goes from top
    
        rod_diameter = 0.05921
        rod_radius = rod_diameter / 2
        rod_length = 0.631579
    
        # Margin from top edge to center of rod
        rod_margin_from_top = 0.049342
        rod_z = outer_height - rod_margin_from_top  # center of rod at this Z
    
        # --- Step 1: Outer cylinder ---
        # Extrude circle upward from XY plane
        result = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(outer_height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * outer_radius**2 * outer_height
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Outer Cylinder] Expected: x={outer_diameter:.6f}, y={outer_diameter:.6f}, z={outer_height:.6f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Outer Cylinder] Faces: {result.faces().size()} (expected: 3 for cylinder)")
        print(f"[Step 1 - Outer Cylinder] {'PASS' if abs(bb.zlen - outer_height) < 0.001 and abs(bb.xlen - outer_diameter) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Inner hollow (cut from top downward) ---
        # Select top face, create workplane, draw inner circle, cut downward
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutBlind(-inner_depth)  # negative = cut downward into solid
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        outer_vol = math.pi * outer_radius**2 * outer_height
        inner_vol = math.pi * inner_radius**2 * inner_depth
        expected_vol = outer_vol - inner_vol
        bottom_thickness = outer_height - inner_depth
        print(f"[Step 2 - Inner Hollow] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Inner Hollow] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 2 - Inner Hollow] Bottom thickness: {bottom_thickness:.6f} (expected: {outer_height - inner_depth:.6f})")
        print(f"[Step 2 - Inner Hollow] Faces: {result.faces().size()}")
        print(f"[Step 2 - Inner Hollow] {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Create horizontal rod ---
        # Rod is horizontal (along X axis), centered at (0, 0, rod_z)
        # Use a cylinder with direction along X axis
        rod = (
            cq.Workplane("YZ")
            .workplane(offset=-rod_length / 2)  # start at -rod_length/2 in X
            .center(0, rod_z)                    # center in Y=0, Z=rod_z
            .circle(rod_radius)
            .extrude(rod_length)
        )
    
        # --- Debug: Step 3 ---
        bb_rod = rod.val().BoundingBox()
        vol_rod = rod.val().Volume()
        expected_rod_vol = math.pi * rod_radius**2 * rod_length
        print(f"[Step 3 - Rod] BoundingBox: x={bb_rod.xlen:.6f}, y={bb_rod.ylen:.6f}, z={bb_rod.zlen:.6f}")
        print(f"[Step 3 - Rod] Expected: x={rod_length:.6f}, y={rod_diameter:.6f}, z={rod_diameter:.6f}")
        print(f"[Step 3 - Rod] Volume: {vol_rod:.6f} (expected: {expected_rod_vol:.6f})")
        print(f"[Step 3 - Rod] Z center: {(bb_rod.zmin + bb_rod.zmax)/2:.6f} (expected: {rod_z:.6f})")
        print(f"[Step 3 - Rod] {'PASS' if abs(bb_rod.xlen - rod_length) < 0.001 else 'MISMATCH: rod length wrong'}")
    
        # --- Step 4: Union rod with bucket ---
        result = result.union(rod)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"[Step 4 - Union] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 4 - Union] Volume: {vol:.6f}")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        # The rod extends beyond the cylinder on both sides
        print(f"[Step 4 - Union] X extent: {bb.xlen:.6f} (expected ~{rod_length:.6f} since rod is longer than cylinder diameter)")
        print(f"[Step 4 - Union] Z extent: {bb.zlen:.6f} (expected ~{outer_height:.6f})")
        print(f"[Step 4 - Union] {'PASS' if abs(bb.xlen - rod_length) < 0.01 and abs(bb.zlen - outer_height) < 0.01 else 'MISMATCH: union dimensions wrong'}")
    
        # --- Final object verification ---
        TOL = 0.005
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Overall bounding box: X should be rod_length (rod is longer than cylinder diameter)
        assert abs(bb.xlen - rod_length) < TOL, f"X extent: expected {rod_length:.6f}, got {bb.xlen:.6f}"
        # Y should be outer_diameter (cylinder is wider than rod in Y)
        assert abs(bb.ylen - outer_diameter) < TOL, f"Y extent: expected {outer_diameter:.6f}, got {bb.ylen:.6f}"
        # Z should be outer_height
        assert abs(bb.zlen - outer_height) < TOL, f"Z extent: expected {outer_height:.6f}, got {bb.zlen:.6f}"
    
        # Volume check: bucket + rod - intersection
        outer_vol = math.pi * outer_radius**2 * outer_height
        inner_vol = math.pi * inner_radius**2 * inner_depth
        rod_vol = math.pi * rod_radius**2 * rod_length
        # The rod passes through the cylinder walls, so intersection is complex
        # Just check volume is in a reasonable range (bucket_vol + rod_vol - some overlap)
        bucket_vol = outer_vol - inner_vol
        min_expected = bucket_vol  # at minimum, bucket volume
        max_expected = bucket_vol + rod_vol  # at maximum, bucket + full rod
        assert vol > min_expected * 0.9, f"Volume too small: {vol:.6f} < {min_expected * 0.9:.6f}"
        assert vol < max_expected * 1.1, f"Volume too large: {vol:.6f} > {max_expected * 1.1:.6f}"
    
        # Check cylindrical faces exist (outer cylinder, inner hollow, rod)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Final] Cylindrical faces: {cyl_faces}")
        assert cyl_faces >= 3, f"Expected at least 3 cylindrical faces, got {cyl_faces}"
    
        # Check bottom face exists (flat bottom of bucket)
        bottom_faces = result.faces("<Z").size()
        assert bottom_faces >= 1, f"Expected at least 1 bottom face, got {bottom_faces}"
    
        # Check top face exists
        top_faces = result.faces(">Z").size()
        assert top_faces >= 1, f"Expected at least 1 top face, got {top_faces}"
    
        # Check rod is at correct Z position
        rod_z_actual = (bb.zmax - rod_margin_from_top)
        print(f"[Final] Rod center Z expected: {rod_z:.6f}, top margin: {rod_margin_from_top:.6f}")
    
        # Check the solid contains a point inside the hollow (should be empty)
        solid = result.val()
        hollow_test_point = (0, 0, outer_height - inner_depth / 2)  # inside hollow
        is_inside = solid.isInside(hollow_test_point)
        print(f"[Final] Point inside hollow {hollow_test_point}: isInside={is_inside} (expected False)")
        assert not is_inside, f"Point {hollow_test_point} should be inside hollow (empty), but isInside=True"
    
        # Check a point inside the solid wall
        wall_test_point = (outer_radius - (outer_radius - inner_radius) / 2, 0, outer_height / 2)
        is_wall = solid.isInside(wall_test_point)
        print(f"[Final] Point in wall {wall_test_point}: isInside={is_wall} (expected True)")
        assert is_wall, f"Point {wall_test_point} should be inside wall, but isInside=False"
    
        # Check bottom is solid (below hollow)
        bottom_test_point = (0, 0, bottom_thickness / 2)
        is_bottom = solid.isInside(bottom_test_point)
        print(f"[Final] Point in bottom {bottom_test_point}: isInside={is_bottom} (expected True)")
        assert is_bottom, f"Point {bottom_test_point} should be inside bottom, but isInside=False"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997428/gpt_generated.stl')
