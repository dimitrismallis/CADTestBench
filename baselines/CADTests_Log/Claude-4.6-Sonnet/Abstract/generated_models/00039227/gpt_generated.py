import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        cyl_radius = 30.0       # cylinder radius (mm)
        cyl_height = 20.0       # cylinder height (mm)
        rect_width = 20.0       # rectangle width (mm)
        rect_height = 10.0      # rectangle height (mm)
    
        # --- Step 1: Create the base cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        face_count = result.faces().size()
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Cylinder] Expected BBox: x={2*cyl_radius:.2f}, y={2*cyl_radius:.2f}, z={cyl_height:.2f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Cylinder] Face count: {face_count} (expected 3: top, bottom, curved side)")
        print(f"[Step 1 - Cylinder] BBox {'PASS' if abs(bb.xlen - 2*cyl_radius) < 0.1 and abs(bb.ylen - 2*cyl_radius) < 0.1 and abs(bb.zlen - cyl_height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] Volume {'PASS' if abs(vol - expected_vol) < 1.0 else 'MISMATCH'}")
    
        # --- Step 2: Cut a rectangular slot through the center of the cylinder ---
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(rect_width, rect_height)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        rect_vol = rect_width * rect_height * cyl_height
        expected_vol2 = expected_vol - rect_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        solid = result.val()
        point_in_cut = (0, 0, 0)
        point_in_solid = (cyl_radius * 0.7, 0, 0)
        print(f"\n[Step 2 - Rect Cut] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Rect Cut] Expected BBox: x={2*cyl_radius:.2f}, y={2*cyl_radius:.2f}, z={cyl_height:.2f}")
        print(f"[Step 2 - Rect Cut] Volume: {vol2:.2f}, Expected ~{expected_vol2:.2f}")
        print(f"[Step 2 - Rect Cut] Total faces: {face_count2}")
        print(f"[Step 2 - Rect Cut] Cylindrical faces: {cyl_faces} (expect >= 1)")
        print(f"[Step 2 - Rect Cut] Planar faces: {plane_faces} (expect >= 6)")
        print(f"[Step 2 - Rect Cut] BBox {'PASS' if abs(bb2.xlen - 2*cyl_radius) < 0.1 and abs(bb2.ylen - 2*cyl_radius) < 0.1 and abs(bb2.zlen - cyl_height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Rect Cut] Volume reduced {'PASS' if vol2 < vol else 'MISMATCH'}")
        print(f"[Step 2 - Rect Cut] Point {point_in_cut} inside solid (expect False): {solid.isInside(point_in_cut)}")
        print(f"[Step 2 - Rect Cut] Point {point_in_solid} inside solid (expect True): {solid.isInside(point_in_solid)}")
        print(f"[Step 2 - Rect Cut] Cut-through {'PASS' if not solid.isInside(point_in_cut) else 'MISMATCH'}")
        print(f"[Step 2 - Rect Cut] Solid body {'PASS' if solid.isInside(point_in_solid) else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box should still match the cylinder extents
        assert abs(bb_f.xlen - 2*cyl_radius) < TOL, \
            f"X extent: expected {2*cyl_radius:.2f}, got {bb_f.xlen:.2f}"
        assert abs(bb_f.ylen - 2*cyl_radius) < TOL, \
            f"Y extent: expected {2*cyl_radius:.2f}, got {bb_f.ylen:.2f}"
        assert abs(bb_f.zlen - cyl_height) < TOL, \
            f"Z extent: expected {cyl_height:.2f}, got {bb_f.zlen:.2f}"
    
        # Volume should be less than the full cylinder (material removed by rect cut)
        assert vol_f < expected_vol, \
            f"Volume should be less than full cylinder {expected_vol:.2f}, got {vol_f:.2f}"
    
        # Volume should be approximately cylinder minus rectangle (within 15%)
        assert abs(vol_f - expected_vol2) / expected_vol < 0.15, \
            f"Volume: expected ~{expected_vol2:.2f}, got {vol_f:.2f}"
    
        # Should have at least 1 cylindrical face (the curved side of the cylinder)
        assert cyl_faces >= 1, \
            f"Expected at least 1 cylindrical face, got {cyl_faces}"
    
        # Should have planar faces: top (2 parts), bottom (2 parts), 2 rect long walls = at least 6
        assert plane_faces >= 6, \
            f"Expected at least 6 planar faces after rect cut, got {plane_faces}"
    
        # The rectangular slot goes all the way through (center point not inside solid)
        assert not solid.isInside((0, 0, 0)), \
            "Center point (0,0,0) should be inside the rectangular cut, not the solid"
    
        # A point well inside the cylinder but outside the rect should be solid
        assert solid.isInside((cyl_radius * 0.7, 0, 0)), \
            f"Point ({cyl_radius*0.7:.1f}, 0, 0) should be inside the solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00039227/gpt_generated.stl')
