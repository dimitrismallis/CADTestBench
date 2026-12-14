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
        main_diameter = 1.5
        main_radius   = main_diameter / 2.0          # 0.75
        height        = 0.1
        hole_diameter = 0.1124
        hole_radius   = hole_diameter / 2.0          # 0.0562
        padding       = 0.041187
        # offset = half main radius - half hole diameter - padding
        offset = main_radius / 2.0 - hole_radius - padding
        print(f"[Params] main_radius={main_radius}, hole_radius={hole_radius}, padding={padding}")
        print(f"[Params] hole offset from center = {offset:.6f}")
        # Expected: 0.375 - 0.0562 - 0.041187 = 0.278013
        print(f"[Params] Expected offset ~ 0.278013")
    
        # --- Step 1: Main cylinder ---
        result = cq.Workplane("XY").cylinder(height, main_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * main_radius**2 * height
        print(f"\n[Step 1 - Main Cylinder] BBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Main Cylinder] Expected: x=1.5, y=1.5, z=0.1")
        print(f"[Step 1 - Main Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Main Cylinder] Faces: {result.faces().size()}")
        print(f"[Step 1 - Main Cylinder] {'PASS' if abs(bb.xlen - 1.5) < 0.01 and abs(bb.zlen - 0.1) < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Four holes in square layout ---
        # Holes at (±offset, ±offset) on the top face
        # Using workplane on top face and pushPoints for the 4 positions
        hole_positions = [
            ( offset,  offset),
            (-offset,  offset),
            (-offset, -offset),
            ( offset, -offset),
        ]
        print(f"\n[Step 2 - Holes] Hole positions (before 45° rotation): {hole_positions}")
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(hole_positions)
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        hole_vol_each = math.pi * hole_radius**2 * height
        expected_vol_with_holes = expected_vol - 4 * hole_vol_each
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Holes] BBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Holes] Volume: {vol:.6f}, Expected: {expected_vol_with_holes:.6f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected 5: 1 outer + 4 holes)")
        print(f"[Step 2 - Holes] {'PASS' if cyl_faces == 5 else 'MISMATCH: cyl face count'}")
    
        # --- Step 3: Rotate 45° around Z-axis ---
        result = result.rotate((0, 0, 0), (0, 0, 1), 45)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"\n[Step 3 - Rotate 45° Z] BBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 3 - Rotate 45° Z] Volume: {vol:.6f} (should be unchanged)")
        print(f"[Step 3 - Rotate 45° Z] {'PASS' if abs(vol - expected_vol_with_holes) < 0.001 else 'MISMATCH: volume changed'}")
    
        # --- Step 4: Rotate 90° around Y-axis ---
        # After this rotation: the disk's axis (Z) becomes aligned with X
        # The disk was centered at origin, so after rotation it stays centered
        result = result.rotate((0, 0, 0), (0, 1, 0), 90)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"\n[Step 4 - Rotate 90° Y] BBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 4 - Rotate 90° Y] Volume: {vol:.6f} (should be unchanged)")
        # After 90° Y rotation: original Z (height=0.1) → X, original X (dia=1.5) → Z
        # So xlen~0.1, ylen~1.5, zlen~1.5
        print(f"[Step 4 - Rotate 90° Y] Expected: x~0.1, y~1.5, z~1.5")
        print(f"[Step 4 - Rotate 90° Y] {'PASS' if abs(bb.xlen - 0.1) < 0.01 and abs(bb.ylen - 1.5) < 0.01 else 'MISMATCH'}")
    
        # --- Step 5: Center the result ---
        # Check current center and translate to origin if needed
        center = result.val().CenterOfBoundBox()
        print(f"\n[Step 5 - Center] Current bounding box center: ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})")
        # Translate to center at origin
        result = result.translate((-center.x, -center.y, -center.z))
    
        # --- Debug: Step 5 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        center_after = result.val().CenterOfBoundBox()
        print(f"[Step 5 - Center] BBox after centering: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 5 - Center] Center after: ({center_after.x:.6f}, {center_after.y:.6f}, {center_after.z:.6f})")
        print(f"[Step 5 - Center] Volume: {vol:.6f}")
        print(f"[Step 5 - Center] {'PASS' if abs(center_after.x) < 0.01 and abs(center_after.y) < 0.01 and abs(center_after.z) < 0.01 else 'MISMATCH: not centered'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box: after 90° Y rotation, x~0.1, y~1.5, z~1.5
        assert abs(bb.xlen - height) < TOL, \
            f"X extent: expected {height}, got {bb.xlen}"
        assert abs(bb.ylen - main_diameter) < TOL, \
            f"Y extent: expected {main_diameter}, got {bb.ylen}"
        assert abs(bb.zlen - main_diameter) < TOL, \
            f"Z extent: expected {main_diameter}, got {bb.zlen}"
    
        # Volume check
        expected_vol_final = math.pi * main_radius**2 * height - 4 * math.pi * hole_radius**2 * height
        assert abs(vol - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {vol:.6f}"
    
        # Cylindrical faces: 1 outer cylinder + 4 holes = 5
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 5, \
            f"Cylindrical faces: expected 5 (1 outer + 4 holes), got {cyl_faces}"
    
        # Centered at origin
        center_final = result.val().CenterOfBoundBox()
        assert abs(center_final.x) < TOL, \
            f"Center X: expected ~0, got {center_final.x}"
        assert abs(center_final.y) < TOL, \
            f"Center Y: expected ~0, got {center_final.y}"
        assert abs(center_final.z) < TOL, \
            f"Center Z: expected ~0, got {center_final.z}"
    
        # Planar faces: top + bottom = 2 flat faces for main cylinder + 8 for holes (top+bottom each) = 10
        planar_faces = result.faces("%Plane").size()
        print(f"\n[Final] Planar faces: {planar_faces}")
        print(f"[Final] Cylindrical faces: {cyl_faces}")
        print(f"[Final] Total faces: {result.faces().size()}")
        print(f"[Final] Volume: {vol:.6f}")
        print(f"[Final] BBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Final] Center: ({center_final.x:.6f}, {center_final.y:.6f}, {center_final.z:.6f})")
        print("All assertions PASSED.")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00034243/gpt_generated.stl')
