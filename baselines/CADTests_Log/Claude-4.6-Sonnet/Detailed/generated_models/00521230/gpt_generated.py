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
        cyl_diameter = 0.02262
        cyl_radius   = cyl_diameter / 2.0   # 0.01131
        cyl_height   = 0.75
    
        hole_diameter = 0.015476
        hole_radius   = hole_diameter / 2.0  # 0.007738
    
        # Cylinder centered at origin: z in [-0.375, +0.375]
        z_top    = cyl_height / 2.0   #  0.375
        z_bottom = -cyl_height / 2.0  # -0.375
    
        # Hole positions along Z axis (cylinder axis = Z)
        z_hole_top  = z_top    - 0.004167   #  0.370833  (near top)
        z_hole_bot1 = z_bottom + 0.123228   # -0.251772  (near bottom)
        z_hole_bot2 = z_bottom + 0.06399    # -0.31101   (near bottom, closer to center)
    
        print(f"[Params] cyl_radius={cyl_radius:.6f}, cyl_height={cyl_height}")
        print(f"[Params] hole_radius={hole_radius:.6f}")
        print(f"[Params] z_hole_top={z_hole_top:.6f}, z_hole_bot1={z_hole_bot1:.6f}, z_hole_bot2={z_hole_bot2:.6f}")
    
        # --- Step 1: Create the main cylinder along Z axis ---
        main_cyl = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = main_cyl.val().BoundingBox()
        vol = main_cyl.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 1 - Main Cylinder] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Main Cylinder] Volume: {vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 1 - Main Cylinder] Faces: {main_cyl.faces().size()} (expected: 3)")
        print(f"[Step 1 - Main Cylinder] {'PASS' if abs(bb.zlen - cyl_height) < 0.001 and abs(bb.xlen - cyl_diameter) < 0.001 else 'MISMATCH'}")
    
        # --- Step 2: Create hole cutter cylinders (perpendicular to Z axis, along Y) ---
        # Each hole cutter is a cylinder along Y axis, long enough to pass through the main cylinder
        cutter_length = cyl_diameter * 2.0  # generous length to ensure full cut
    
        # Hole 1: near top at z_hole_top
        hole1 = (
            cq.Workplane(cq.Plane(origin=(0, 0, z_hole_top), xDir=(1, 0, 0), normal=(0, 1, 0)))
            .circle(hole_radius)
            .extrude(cutter_length, both=True)
        )
    
        # --- Debug: Step 2a ---
        bb1 = hole1.val().BoundingBox()
        print(f"[Step 2a - Hole1 cutter] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 2a - Hole1 cutter] Center z: {(bb1.zmin+bb1.zmax)/2:.6f} (expected {z_hole_top:.6f})")
        print(f"[Step 2a - Hole1 cutter] {'PASS' if abs((bb1.zmin+bb1.zmax)/2 - z_hole_top) < 0.001 else 'MISMATCH'}")
    
        # Hole 2: near bottom #1 at z_hole_bot1
        hole2 = (
            cq.Workplane(cq.Plane(origin=(0, 0, z_hole_bot1), xDir=(1, 0, 0), normal=(0, 1, 0)))
            .circle(hole_radius)
            .extrude(cutter_length, both=True)
        )
    
        # --- Debug: Step 2b ---
        bb2 = hole2.val().BoundingBox()
        print(f"[Step 2b - Hole2 cutter] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2b - Hole2 cutter] Center z: {(bb2.zmin+bb2.zmax)/2:.6f} (expected {z_hole_bot1:.6f})")
        print(f"[Step 2b - Hole2 cutter] {'PASS' if abs((bb2.zmin+bb2.zmax)/2 - z_hole_bot1) < 0.001 else 'MISMATCH'}")
    
        # Hole 3: near bottom #2 at z_hole_bot2
        hole3 = (
            cq.Workplane(cq.Plane(origin=(0, 0, z_hole_bot2), xDir=(1, 0, 0), normal=(0, 1, 0)))
            .circle(hole_radius)
            .extrude(cutter_length, both=True)
        )
    
        # --- Debug: Step 2c ---
        bb3 = hole3.val().BoundingBox()
        print(f"[Step 2c - Hole3 cutter] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 2c - Hole3 cutter] Center z: {(bb3.zmin+bb3.zmax)/2:.6f} (expected {z_hole_bot2:.6f})")
        print(f"[Step 2c - Hole3 cutter] {'PASS' if abs((bb3.zmin+bb3.zmax)/2 - z_hole_bot2) < 0.001 else 'MISMATCH'}")
    
        # --- Step 3: Cut holes from main cylinder ---
        result = main_cyl.cut(hole1).cut(hole2).cut(hole3)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol_after  = result.val().Volume()
        vol_before = main_cyl.val().Volume()
        cyl_faces  = result.faces('%Cylinder').size()
        all_faces  = result.faces().size()
        print(f"[Step 3 - After Cuts] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - After Cuts] Volume: {vol_after:.8f} (before: {vol_before:.8f})")
        print(f"[Step 3 - After Cuts] Volume reduced: {vol_after < vol_before}")
        print(f"[Step 3 - After Cuts] Cylindrical faces: {cyl_faces}")
        print(f"[Step 3 - After Cuts] All faces: {all_faces}")
        print(f"[Step 3 - After Cuts] {'PASS' if vol_after < vol_before and cyl_faces >= 4 else 'MISMATCH'}")
    
        # --- Step 4: Rotate 90° about X axis so cylinder lies along Y axis ---
        result = result.rotateAboutCenter((1, 0, 0), 90)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        print(f"[Step 4 - After Rotation] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 4 - After Rotation] Expected: x={cyl_diameter:.6f}, y={cyl_height:.6f}, z={cyl_diameter:.6f}")
        print(f"[Step 4 - After Rotation] {'PASS' if abs(bb.ylen - cyl_height) < 0.001 else 'MISMATCH: Y should be cyl_height'}")
    
        # --- Step 5: Translate so the bottom of the bounding box sits at z=0 ---
        bb_pre = result.val().BoundingBox()
        result = result.translate((0, 0, -bb_pre.zmin))
    
        # --- Debug: Step 5 ---
        bb = result.val().BoundingBox()
        vol5 = result.val().Volume()
        print(f"[Step 5 - After Translation] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 5 - After Translation] zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
        print(f"[Step 5 - After Translation] Volume: {vol5:.8f}")
        print(f"[Step 5 - After Translation] {'PASS' if abs(bb.zmin) < 0.001 else 'MISMATCH: zmin should be ~0'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_final = result.val().BoundingBox()
        shape = result.val()
    
        # After 90° rotation about X: cylinder along Y
        # x extent = cyl_diameter, y extent = cyl_height, z extent = cyl_diameter
        assert abs(bb_final.xlen - cyl_diameter) < TOL, \
            f"X extent: expected {cyl_diameter:.6f}, got {bb_final.xlen:.6f}"
        assert abs(bb_final.ylen - cyl_height) < TOL, \
            f"Y extent: expected {cyl_height:.6f}, got {bb_final.ylen:.6f}"
        assert abs(bb_final.zlen - cyl_diameter) < TOL, \
            f"Z extent: expected {cyl_diameter:.6f}, got {bb_final.zlen:.6f}"
    
        # zmin should be ~0 after translation
        assert abs(bb_final.zmin) < TOL, \
            f"zmin should be ~0 after translation, got {bb_final.zmin:.6f}"
    
        # Volume should be less than full cylinder (3 holes removed)
        full_cyl_vol = math.pi * cyl_radius**2 * cyl_height
        assert shape.Volume() < full_cyl_vol, \
            f"Volume should be less than full cylinder {full_cyl_vol:.8f}, got {shape.Volume():.8f}"
        assert shape.Volume() > 0, \
            f"Volume must be positive, got {shape.Volume():.8f}"
    
        # Should have at least 4 cylindrical faces (1 main outer + 3 hole inner surfaces)
        # OCCT may split the outer cylinder surface at hole intersections, giving more faces
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces >= 4, \
            f"Expected at least 4 cylindrical faces (1 main + 3 holes), got {cyl_faces}"
    
        # Verify volume reduction is reasonable
        # Each hole passes through the cylinder diameter at most
        # Upper bound on removed volume: 3 * pi * hole_radius^2 * cyl_diameter
        max_hole_vol = 3.0 * math.pi * hole_radius**2 * cyl_diameter
        assert shape.Volume() > full_cyl_vol - max_hole_vol, \
            f"Volume reduced too much: {shape.Volume():.8f} vs min expected {full_cyl_vol - max_hole_vol:.8f}"
    
        # Verify holes exist: the center of each hole should NOT be inside the solid
        # After rotation (90° about X): original (x,y,z) → (x, -z, y)
        # After translation: z += cyl_radius (since zmin was -cyl_radius before translate)
        # Hole centers were at (0, 0, z_hole_*) before rotation
        # After 90° X rotation: (x,y,z) → (x, -z, y)
        # So (0, 0, z_hole_top) → (0, -z_hole_top, 0) → after translate z += cyl_radius → (0, -z_hole_top, cyl_radius)
        cyl_center_z = cyl_radius  # center of cylinder cross-section after translation
    
        # Hole 1 center (at the axis of the hole, inside the cylinder bore)
        hole1_center = (0, -z_hole_top, cyl_center_z)
        hole2_center = (0, -z_hole_bot1, cyl_center_z)
        hole3_center = (0, -z_hole_bot2, cyl_center_z)
    
        h1_inside = shape.isInside(hole1_center, tolerance=1e-5)
        h2_inside = shape.isInside(hole2_center, tolerance=1e-5)
        h3_inside = shape.isInside(hole3_center, tolerance=1e-5)
    
        print(f"[Final] Hole1 center {hole1_center} inside solid: {h1_inside} (expected False)")
        print(f"[Final] Hole2 center {hole2_center} inside solid: {h2_inside} (expected False)")
        print(f"[Final] Hole3 center {hole3_center} inside solid: {h3_inside} (expected False)")
    
        assert not h1_inside, \
            f"Hole 1 center should be outside solid (hole was cut), but isInside=True"
        assert not h2_inside, \
            f"Hole 2 center should be outside solid (hole was cut), but isInside=True"
        assert not h3_inside, \
            f"Hole 3 center should be outside solid (hole was cut), but isInside=True"
    
        # Verify a point solidly inside the cylinder body IS inside
        # Pick a point at the cylinder axis, away from holes
        # Cylinder axis is along Y after rotation. Center of cylinder cross-section at z=cyl_radius.
        # Pick y=0 (middle of cylinder length), x=0, z=cyl_radius
        body_point = (0, 0, cyl_center_z)
        body_inside = shape.isInside(body_point, tolerance=1e-5)
        print(f"[Final] Body center {body_point} inside solid: {body_inside} (expected True)")
        assert body_inside, \
            f"Body center should be inside solid, but isInside=False"
    
        print(f"\n[Final Verification] All assertions passed!")
        print(f"[Final Verification] Bounding box: {bb_final.xlen:.6f} x {bb_final.ylen:.6f} x {bb_final.zlen:.6f}")
        print(f"[Final Verification] Volume: {shape.Volume():.8f} (full cyl: {full_cyl_vol:.8f})")
        print(f"[Final Verification] Cylindrical faces: {cyl_faces}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00521230/gpt_generated.stl')
