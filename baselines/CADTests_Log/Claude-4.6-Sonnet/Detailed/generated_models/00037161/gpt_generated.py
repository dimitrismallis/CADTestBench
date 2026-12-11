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
        sq_len   = 1.5      # square length (X)
        sq_wid   = 1.5      # square width  (Y)
        sq_h     = 0.0255   # square height (Z)
        rect_len = 0.12     # cutout length (X)
        rect_wid = 0.24     # cutout width  (Y)
    
        # --- Step 1: Base square plate 1.5 x 1.5 x 0.0255 ---
        # box() is centered by default → spans Z from -sq_h/2 to +sq_h/2
        result = cq.Workplane("XY").box(sq_len, sq_wid, sq_h)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = sq_len * sq_wid * sq_h
        face_count = result.faces().size()
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base plate] Expected:    x={sq_len:.6f}, y={sq_wid:.6f}, z={sq_h:.6f}")
        print(f"[Step 1 - Base plate] Volume: {vol:.8f} (expected: {expected_vol:.8f})")
        print(f"[Step 1 - Base plate] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base plate] Z range: [{bb.zmin:.6f}, {bb.zmax:.6f}] (expected: [{-sq_h/2:.6f}, {sq_h/2:.6f}])")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - sq_len) < 1e-4 and abs(bb.ylen - sq_wid) < 1e-4 and abs(bb.zlen - sq_h) < 1e-4 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut central rectangular hole 0.12 x 0.24 x through ---
        # Select top face, create workplane, draw rectangle at center, cut through all
        result = (
            result
            .faces(">Z").workplane()
            .rect(rect_len, rect_wid)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cutout_vol = rect_len * rect_wid * sq_h
        expected_vol2 = expected_vol - cutout_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"\n[Step 2 - Cutout] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Cutout] Expected:    x={sq_len:.6f}, y={sq_wid:.6f}, z={sq_h:.6f}")
        print(f"[Step 2 - Cutout] Volume: {vol2:.8f} (expected: {expected_vol2:.8f})")
        print(f"[Step 2 - Cutout] Total faces: {face_count2} (expected: 10)")
        print(f"[Step 2 - Cutout] Planar faces: {plane_faces} (expected: 10)")
        print(f"[Step 2 - Cutout] Cylindrical faces: {cyl_faces} (expected: 0)")
        print(f"[Step 2 - Cutout] BBox check: {'PASS' if abs(bb2.xlen - sq_len) < 1e-4 and abs(bb2.ylen - sq_wid) < 1e-4 and abs(bb2.zlen - sq_h) < 1e-4 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 2 - Cutout] Volume check: {'PASS' if abs(vol2 - expected_vol2) < 1e-6 else 'MISMATCH: volume wrong'}")
    
        # --- Debug: Check center of mass ---
        # Box is centered at origin → CoM should be at (0, 0, 0)
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 2 - Center of Mass] CoM: ({com.x:.8f}, {com.y:.8f}, {com.z:.8f})")
        print(f"[Step 2 - Center of Mass] Expected: (0.0, 0.0, 0.0) — box centered at origin, symmetric cutout")
        print(f"[Step 2 - Center of Mass] {'PASS' if abs(com.x) < 1e-6 and abs(com.y) < 1e-6 and abs(com.z) < 1e-6 else 'MISMATCH: center of mass off'}")
    
        # --- Debug: Verify hole exists — center point should NOT be inside solid ---
        center_point = (0.0, 0.0, 0.0)
        inside = result.val().isInside(center_point)
        print(f"\n[Step 2 - Hole check] Point at center {center_point} isInside solid: {inside}")
        print(f"[Step 2 - Hole check] Expected: False (should be empty — inside the cutout)")
        print(f"[Step 2 - Hole check] {'PASS' if not inside else 'MISMATCH: center point should be outside solid'}")
    
        # --- Debug: Verify a point in the plate material IS inside ---
        solid_point = (0.6, 0.6, 0.0)
        inside_solid = result.val().isInside(solid_point)
        print(f"\n[Step 2 - Solid check] Point at {solid_point} isInside solid: {inside_solid}")
        print(f"[Step 2 - Solid check] Expected: True (should be inside the plate material)")
        print(f"[Step 2 - Solid check] {'PASS' if inside_solid else 'MISMATCH: point should be inside solid'}")
    
        # --- Debug: Verify cutout dimensions via face intersection ---
        # A vertical line through the cutout center should intersect 2 faces (top and bottom)
        faces_hit = result.val().facesIntersectedByLine((0.0, 0.0, -1.0), (0, 0, 1))
        print(f"\n[Step 2 - Line through cutout] Faces intersected by vertical line at (0,0): {len(faces_hit)}")
        print(f"[Step 2 - Line through cutout] Expected: 0 (line passes through the hole, no solid faces hit)")
    
        # A vertical line through the solid part should intersect 2 faces (top and bottom)
        faces_hit_solid = result.val().facesIntersectedByLine((0.6, 0.6, -1.0), (0, 0, 1))
        print(f"[Step 2 - Line through solid] Faces intersected by vertical line at (0.6,0.6): {len(faces_hit_solid)}")
        print(f"[Step 2 - Line through solid] Expected: 2 (top and bottom faces)")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
        cutout_vol_f = rect_len * rect_wid * sq_h
        expected_vol_f = sq_len * sq_wid * sq_h - cutout_vol_f
    
        # Bounding box must match the outer square plate
        assert abs(bb_f.xlen - sq_len) < TOL, \
            f"X length: expected {sq_len}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - sq_wid) < TOL, \
            f"Y width: expected {sq_wid}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - sq_h) < TOL, \
            f"Z height: expected {sq_h}, got {bb_f.zlen}"
    
        # Z range: box centered at origin → -sq_h/2 to +sq_h/2
        assert abs(bb_f.zmin - (-sq_h / 2)) < TOL, \
            f"Z min: expected {-sq_h/2}, got {bb_f.zmin}"
        assert abs(bb_f.zmax - (sq_h / 2)) < TOL, \
            f"Z max: expected {sq_h/2}, got {bb_f.zmax}"
    
        # Volume: plate minus rectangular cutout
        assert abs(vol_f - expected_vol_f) < 1e-6, \
            f"Volume: expected {expected_vol_f:.8f}, got {vol_f:.8f}"
    
        # No cylindrical faces (rectangular cutout, not circular)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # All faces should be planar
        total_faces = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == total_faces, \
            f"All faces should be planar: total={total_faces}, planar={planar_faces}"
    
        # Face count: top(1) + bottom(1) + 4 outer sides + 4 inner cutout walls = 10
        assert total_faces == 10, \
            f"Face count: expected 10, got {total_faces}"
    
        # Center of mass: box centered at origin, symmetric cutout → CoM at (0, 0, 0)
        com_f = cq.Shape.centerOfMass(result.val())
        assert abs(com_f.x) < TOL, \
            f"CoM X: expected 0.0, got {com_f.x}"
        assert abs(com_f.y) < TOL, \
            f"CoM Y: expected 0.0, got {com_f.y}"
        assert abs(com_f.z) < TOL, \
            f"CoM Z: expected 0.0 (box centered at origin), got {com_f.z}"
    
        # The center of the cutout should NOT be inside the solid
        assert not result.val().isInside((0.0, 0.0, 0.0)), \
            "Center point (0,0,0) should be outside solid (inside the cutout)"
    
        # A point in the plate material should be inside the solid
        assert result.val().isInside((0.6, 0.6, 0.0)), \
            "Point (0.6, 0.6, 0.0) should be inside the solid plate"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00037161/gpt_generated.stl')
