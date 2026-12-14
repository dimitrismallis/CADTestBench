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
        cyl_diameter = 0.95
        cyl_radius   = cyl_diameter / 2.0   # 0.475
        cyl_height   = 0.475
    
        rect_width   = 0.76    # ~4/5 of diameter (0.95 * 4/5 = 0.76)
        rect_length  = 0.7     # length of rectangle
        rect_height  = 0.0275  # thin dimension (height of rectangle in 2D? or extrusion?)
        rect_extrude = 0.2375  # extrusion height (~half of cylinder height)
    
        # --- Step 1: Base cylinder ---
        # Draw circle diameter=0.95, extrude height=0.475
        result = (
            cq.Workplane("XY")
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Cylinder] Expected bbox: x={cyl_diameter:.4f}, y={cyl_diameter:.4f}, z={cyl_height:.4f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Cylinder] Face count: {face_count} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb.xlen - cyl_diameter) < 0.01 and abs(bb.zlen - cyl_height) < 0.01 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 2: Add thin rectangle on top of cylinder ---
        # Rectangle: width=0.76, length=0.7, extruded 0.2375 upward
        # Centered on top face of cylinder
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(rect_width, rect_length)
            .extrude(rect_extrude)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cyl_vol = math.pi * cyl_radius**2 * cyl_height
        rect_vol = rect_width * rect_length * rect_extrude
        expected_vol2 = cyl_vol + rect_vol
        face_count2 = result.faces().size()
        print(f"[Step 2 - Rectangle extruded] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Rectangle extruded] Expected total height: {cyl_height + rect_extrude:.4f}")
        print(f"[Step 2 - Rectangle extruded] Volume: {vol2:.6f}, Expected ~{expected_vol2:.6f}")
        print(f"[Step 2 - Rectangle extruded] Face count: {face_count2}")
        total_z = cyl_height + rect_extrude
        print(f"[Step 2 - Rectangle extruded] {'PASS' if abs(bb2.zlen - total_z) < 0.01 else 'MISMATCH: total height wrong'}")
        print(f"[Step 2 - Rectangle extruded] {'PASS' if abs(bb2.xlen - cyl_diameter) < 0.01 else 'MISMATCH: x extent wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        total_height = cyl_height + rect_extrude  # 0.475 + 0.2375 = 0.7125
        assert abs(bb_final.xlen - cyl_diameter) < TOL, \
            f"X extent: expected {cyl_diameter}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - cyl_diameter) < TOL, \
            f"Y extent: expected {cyl_diameter}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - total_height) < TOL, \
            f"Z extent (total height): expected {total_height}, got {bb_final.zlen}"
    
        # Z extents
        assert abs(bb_final.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb_final.zmin}"
        assert abs(bb_final.zmax - total_height) < TOL, \
            f"Z max: expected {total_height}, got {bb_final.zmax}"
    
        # Volume check: cylinder + rectangular prism
        cyl_vol = math.pi * cyl_radius**2 * cyl_height
        rect_vol = rect_width * rect_length * rect_extrude
        expected_total_vol = cyl_vol + rect_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.05, \
            f"Volume: expected ~{expected_total_vol:.4f}, got {actual_vol:.4f}"
    
        # Cylindrical face (the side of the cylinder)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 1, \
            f"Expected at least 1 cylindrical face, got {cyl_face_count}"
    
        # The rectangle extrusion should add planar faces
        planar_face_count = result.faces("%Plane").size()
        assert planar_face_count >= 2, \
            f"Expected at least 2 planar faces, got {planar_face_count}"
    
        # Center of mass should be near X=0, Y=0 (symmetric)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
    
        # Rectangle top face should be at total_height
        top_face_z = result.faces(">Z").val().Center().z
        assert abs(top_face_z - total_height) < TOL, \
            f"Top face Z center: expected {total_height}, got {top_face_z}"
    
        print("\n[Final Verification] All assertions passed!")
        print(f"  Cylinder: diameter={cyl_diameter}, height={cyl_height}")
        print(f"  Rectangle: {rect_width} x {rect_length}, extruded {rect_extrude}")
        print(f"  Total height: {total_height}")
        print(f"  Total volume: {actual_vol:.6f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00672355/gpt_generated.stl')
