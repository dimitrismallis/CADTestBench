import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        cyl_radius = 10.0          # cylinder radius
        cyl_diameter = 2 * cyl_radius  # = 20
        cyl_height = 20.0          # cylinder height
    
        rect_width = (4.0 / 5.0) * cyl_diameter   # = 16.0
        rect_height = (1.0 / 10.0) * rect_width    # = 1.6  (thin dimension)
        rect_extrude = cyl_height / 2.0            # = 10.0
    
        print(f"[Params] cyl_radius={cyl_radius}, cyl_diameter={cyl_diameter}, cyl_height={cyl_height}")
        print(f"[Params] rect_width={rect_width}, rect_height={rect_height}, rect_extrude={rect_extrude}")
    
        # --- Step 1: Base cylinder ---
        # Draw a circle of radius 10 on XY plane and extrude to height 20
        result = cq.Workplane("XY").circle(cyl_radius).extrude(cyl_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 1 - Cylinder] Expected bbox: x={cyl_diameter:.1f}, y={cyl_diameter:.1f}, z={cyl_height:.1f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.3f}, Expected: {expected_vol:.3f}")
        print(f"[Step 1 - Cylinder] Face count: {face_count} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb.xlen - cyl_diameter) < 0.01 and abs(bb.zlen - cyl_height) < 0.01 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 2: Draw rectangle on top face and extrude ---
        # Select top face (>Z), set workplane, draw centered rectangle, extrude upward
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(rect_width, rect_height)
            .extrude(rect_extrude)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        face_count2 = result.faces().size()
        cyl_faces2 = result.faces("%Cylinder").size()
        plane_faces2 = result.faces("%Plane").size()
    
        # Expected bounding box:
        # X: rect_width=16 < cyl_diameter=20, so still 20
        # Y: rect_height=1.6 < cyl_diameter=20, so still 20
        # Z: cyl_height + rect_extrude = 20 + 10 = 30
        expected_z = cyl_height + rect_extrude
        cyl_vol = math.pi * cyl_radius**2 * cyl_height
        rect_vol = rect_width * rect_height * rect_extrude
        expected_total_vol = cyl_vol + rect_vol
    
        print(f"[Step 2 - Rect Extrude] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Rect Extrude] Expected bbox: x={cyl_diameter:.1f}, y={cyl_diameter:.1f}, z={expected_z:.1f}")
        print(f"[Step 2 - Rect Extrude] Volume: {vol2:.3f}, Expected: {expected_total_vol:.3f}")
        print(f"[Step 2 - Rect Extrude] Face count: {face_count2}")
        print(f"[Step 2 - Rect Extrude] Cylindrical faces: {cyl_faces2} (expected 1)")
        print(f"[Step 2 - Rect Extrude] Planar faces: {plane_faces2}")
        print(f"[Step 2 - Rect Extrude] Z extent: {bb2.zmin:.3f} to {bb2.zmax:.3f}")
        print(f"[Step 2 - Rect Extrude] {'PASS' if abs(bb2.xlen - cyl_diameter) < 0.01 and abs(bb2.zlen - expected_z) < 0.01 else 'MISMATCH: final dimensions wrong'}")
    
        # --- Final object verification ---
        TOL = 0.05
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - cyl_diameter) < TOL, \
            f"X extent: expected {cyl_diameter}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - cyl_diameter) < TOL, \
            f"Y extent: expected {cyl_diameter}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - (cyl_height + rect_extrude)) < TOL, \
            f"Z extent: expected {cyl_height + rect_extrude}, got {bb_final.zlen:.4f}"
    
        # Z range: base at 0 (centered=True means z from -cyl_height/2 to +cyl_height/2 by default)
        # Actually cq.Workplane("XY").circle().extrude() centers the extrusion at z=0 to z=cyl_height
        # Let's check zmin and zmax
        print(f"[Final] zmin={bb_final.zmin:.3f}, zmax={bb_final.zmax:.3f}")
        assert bb_final.zmin < bb_final.zmax, "Z range invalid"
        assert abs(bb_final.zlen - 30.0) < TOL, \
            f"Total Z height: expected 30.0, got {bb_final.zlen:.4f}"
    
        # Volume check
        vol_final = result.val().Volume()
        cyl_vol_exp = math.pi * cyl_radius**2 * cyl_height
        rect_vol_exp = rect_width * rect_height * rect_extrude
        expected_vol_final = cyl_vol_exp + rect_vol_exp
        vol_tol_frac = 0.01  # 1% tolerance
        assert abs(vol_final - expected_vol_final) / expected_vol_final < vol_tol_frac, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {vol_final:.2f}"
    
        # Cylindrical face: exactly 1 (the side of the cylinder)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Rectangle fin dimensions: top face of fin should be at zmax
        # The fin top face should have area = rect_width * rect_height
        top_faces = result.faces(">Z")
        top_face_area = top_faces.val().Area()
        expected_top_area = rect_width * rect_height
        assert abs(top_face_area - expected_top_area) / expected_top_area < 0.01, \
            f"Top face area: expected {expected_top_area:.2f}, got {top_face_area:.2f}"
    
        # The rectangle fin should be centered: check center of top face is near (0,0,zmax)
        top_center = top_faces.val().Center()
        assert abs(top_center.x) < TOL, \
            f"Top face center X: expected ~0, got {top_center.x:.4f}"
        assert abs(top_center.y) < TOL, \
            f"Top face center Y: expected ~0, got {top_center.y:.4f}"
    
        # Rect width check: the fin should span rect_width in X
        # (since rect is drawn with width=rect_width along X)
        # Check via bounding box of top face
        top_bb = top_faces.val().BoundingBox()
        print(f"[Final] Top face bbox: x={top_bb.xlen:.3f}, y={top_bb.ylen:.3f}")
        assert abs(top_bb.xlen - rect_width) < TOL, \
            f"Top face X width: expected {rect_width}, got {top_bb.xlen:.4f}"
        assert abs(top_bb.ylen - rect_height) < TOL, \
            f"Top face Y height: expected {rect_height}, got {top_bb.ylen:.4f}"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00672355/gpt_generated.stl')
