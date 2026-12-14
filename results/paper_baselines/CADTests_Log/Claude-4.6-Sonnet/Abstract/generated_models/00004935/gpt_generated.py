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
        big_radius    = 30.0   # radius of the large base circle
        big_height    = 20.0   # extrusion height of the base cylinder
        small_radius  = 20.0   # radius of the smaller top circle
        small_height  = 15.0   # extrusion height of the top cylinder
    
        # --- Step 1: Create the large base cylinder ---
        # Draw a circle of radius 30 on the XY plane and extrude it 20mm upward
        base = cq.Workplane("XY").circle(big_radius).extrude(big_height)
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = math.pi * big_radius**2 * big_height
        face_count1 = base.faces().size()
        cyl_faces1  = base.faces("%Cylinder").size()
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Base Cylinder] Expected BBox: x={2*big_radius:.2f}, y={2*big_radius:.2f}, z={big_height:.2f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol1:.4f}, Expected: {expected_vol1:.4f}")
        print(f"[Step 1 - Base Cylinder] Face count: {face_count1} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Base Cylinder] Cylindrical faces: {cyl_faces1} (expected 1)")
        print(f"[Step 1 - Base Cylinder] BBox PASS" if (
            abs(bb1.xlen - 2*big_radius) < 0.01 and
            abs(bb1.ylen - 2*big_radius) < 0.01 and
            abs(bb1.zlen - big_height)   < 0.01
        ) else "[Step 1 - Base Cylinder] BBox MISMATCH")
        print(f"[Step 1 - Base Cylinder] Volume {'PASS' if abs(vol1 - expected_vol1) < 0.1 else 'MISMATCH'}")
    
        # --- Step 2: Create the smaller top cylinder on top of the base ---
        # Select the top face of the base cylinder, set a new workplane there,
        # draw a circle of radius 20 and extrude it 15mm upward
        result = (
            base
            .faces(">Z")
            .workplane()
            .circle(small_radius)
            .extrude(small_height)
        )
    
        # --- Debug: Step 2 ---
        bb2   = result.val().BoundingBox()
        vol2  = result.val().Volume()
        # Total volume = base cylinder + top cylinder
        expected_vol2 = (math.pi * big_radius**2 * big_height +
                         math.pi * small_radius**2 * small_height)
        face_count2 = result.faces().size()
        cyl_faces2  = result.faces("%Cylinder").size()
        total_height = big_height + small_height
        print(f"\n[Step 2 - Top Cylinder] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Top Cylinder] Expected BBox: x={2*big_radius:.2f}, y={2*big_radius:.2f}, z={total_height:.2f}")
        print(f"[Step 2 - Top Cylinder] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Top Cylinder] Face count: {face_count2} (expected 5: 2 flat tops, 1 annular ring, 2 cylindrical sides)")
        print(f"[Step 2 - Top Cylinder] Cylindrical faces: {cyl_faces2} (expected 2)")
        print(f"[Step 2 - Top Cylinder] BBox {'PASS' if (abs(bb2.xlen - 2*big_radius) < 0.01 and abs(bb2.ylen - 2*big_radius) < 0.01 and abs(bb2.zlen - total_height) < 0.01) else 'MISMATCH'}")
        print(f"[Step 2 - Top Cylinder] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - 2*big_radius) < TOL, \
            f"X extent: expected {2*big_radius:.2f}, got {bb.xlen:.2f}"
        assert abs(bb.ylen - 2*big_radius) < TOL, \
            f"Y extent: expected {2*big_radius:.2f}, got {bb.ylen:.2f}"
        assert abs(bb.zlen - (big_height + small_height)) < TOL, \
            f"Z extent: expected {big_height + small_height:.2f}, got {bb.zlen:.2f}"
    
        # Z extents: base starts at 0, top ends at big_height + small_height
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin:.2f}"
        assert abs(bb.zmax - (big_height + small_height)) < TOL, \
            f"Z max: expected {big_height + small_height:.2f}, got {bb.zmax:.2f}"
    
        # Volume check
        expected_total_vol = (math.pi * big_radius**2 * big_height +
                              math.pi * small_radius**2 * small_height)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected {expected_total_vol:.2f}, got {actual_vol:.2f}"
    
        # Cylindrical faces: 2 (one for each cylinder's curved surface)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Total face count: 5
        # - bottom flat face of base cylinder
        # - curved side of base cylinder
        # - annular ring (top of base, minus the area covered by small cylinder)
        # - curved side of small cylinder
        # - top flat face of small cylinder
        assert result.faces().size() == 5, \
            f"Total faces: expected 5, got {result.faces().size()}"
    
        # The top face should be at z = big_height + small_height = 35
        top_face_z = result.faces(">Z").val().Center().z
        assert abs(top_face_z - (big_height + small_height)) < TOL, \
            f"Top face Z center: expected {big_height + small_height:.2f}, got {top_face_z:.2f}"
    
        # The bottom face should be at z = 0
        bot_face_z = result.faces("<Z").val().Center().z
        assert abs(bot_face_z - 0.0) < TOL, \
            f"Bottom face Z center: expected 0.0, got {bot_face_z:.2f}"
    
        # Symmetry: center of mass should be on the Z axis (x≈0, y≈0)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y:.4f}"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00004935/gpt_generated.stl')
