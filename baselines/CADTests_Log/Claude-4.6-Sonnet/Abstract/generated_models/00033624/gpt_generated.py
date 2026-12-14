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
        length = 100.0   # long dimension (X)
        width  = 20.0    # short dimension (Y)
        height = 5.0     # extrusion height (Z)
        hole_d = 6.0     # hole diameter
        hole_r = hole_d / 2.0
        # Holes near each end: offset from center = ±40mm (10mm from each end)
        hole_offset_x = 40.0
        hole_offset_y = 0.0  # centered in Y
    
        # --- Step 1: Create the long rectangle base and extrude ---
        # .box() is centered by default → spans X:[-50,50], Y:[-10,10], Z:[-2.5,2.5]
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base box] Expected:    x={length:.2f}, y={width:.2f}, z={height:.2f}")
        print(f"[Step 1 - Base box] BBox range Z: [{bb.zmin:.2f}, {bb.zmax:.2f}] (expected [-2.5, 2.5])")
        print(f"[Step 1 - Base box] Volume: {vol:.4f} | Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Base box] Face count: {face_count} (expected 6 for a plain box)")
        print(f"[Step 1 - Base box] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f}) (expected 0,0,0)")
        print(f"[Step 1 - Base box] BBox {'PASS' if abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Base box] Volume {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH: volume wrong'}")
        print(f"[Step 1 - Base box] Faces {'PASS' if face_count == 6 else 'MISMATCH: face count wrong'}")
        print(f"[Step 1 - Base box] CoM Z {'PASS' if abs(com.z) < 0.01 else 'MISMATCH: CoM Z wrong'}")
    
        # --- Step 2: Add two through-holes near each end of the rectangle ---
        # Holes at (±hole_offset_x, 0) on the top face, drilled through the full height
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(hole_offset_x, hole_offset_y), (-hole_offset_x, hole_offset_y)])
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = 2 * math.pi * (hole_r ** 2) * height
        expected_vol2 = expected_vol - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        com2 = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 2 - Two holes] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Two holes] BBox range Z: [{bb2.zmin:.2f}, {bb2.zmax:.2f}] (expected [-2.5, 2.5])")
        print(f"[Step 2 - Two holes] Volume: {vol2:.4f} | Expected ~{expected_vol2:.4f}")
        print(f"[Step 2 - Two holes] Cylindrical faces: {cyl_faces} (expected 2, one per hole)")
        # With 2 through-holes: 4 side faces + 1 top (with 2 inner loops) + 1 bottom (with 2 inner loops)
        # + 2 cylindrical walls = 8 total faces
        print(f"[Step 2 - Two holes] Total faces: {total_faces} (expected 8: 4 sides + 1 top + 1 bottom + 2 cyl)")
        print(f"[Step 2 - Two holes] Center of mass: ({com2.x:.6f}, {com2.y:.6f}, {com2.z:.6f}) (expected ~0,0,0)")
        print(f"[Step 2 - Two holes] BBox {'PASS' if abs(bb2.xlen - length) < 0.01 and abs(bb2.ylen - width) < 0.01 and abs(bb2.zlen - height) < 0.01 else 'MISMATCH: dimensions changed'}")
        print(f"[Step 2 - Two holes] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.02 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Two holes] Cyl faces {'PASS' if cyl_faces == 2 else 'MISMATCH: wrong number of cylindrical faces'}")
        print(f"[Step 2 - Two holes] Total faces {'PASS' if total_faces == 8 else 'MISMATCH: wrong total face count'}")
        print(f"[Step 2 - Two holes] CoM Z {'PASS' if abs(com2.z) < 0.01 else 'MISMATCH: CoM Z wrong'}")
    
        # --- Verify hole positions using facesIntersectedByLine ---
        solid = result.val()
        # At hole center: ray passes through empty space → 0 faces intersected
        faces_pos = solid.facesIntersectedByLine((hole_offset_x, 0, 10), (0, 0, -1))
        faces_neg = solid.facesIntersectedByLine((-hole_offset_x, 0, 10), (0, 0, -1))
        # At solid center (no hole): ray hits top face + bottom face → 2 faces
        faces_center = solid.facesIntersectedByLine((0, 0, 10), (0, 0, -1))
        # At a solid point near hole but not in hole (offset in Y by hole_r + 2)
        solid_near_hole_y = hole_r + 3.0  # outside hole radius, still within width/2=10
        faces_solid_near = solid.facesIntersectedByLine((hole_offset_x, solid_near_hole_y, 10), (0, 0, -1))
    
        print(f"\n[Step 2 - Hole check] Faces at +X hole center (through hole): {len(faces_pos)} (expected 0 - empty space)")
        print(f"[Step 2 - Hole check] Faces at -X hole center (through hole): {len(faces_neg)} (expected 0 - empty space)")
        print(f"[Step 2 - Hole check] Faces at center (solid): {len(faces_center)} (expected 2: top + bottom)")
        print(f"[Step 2 - Hole check] Faces near hole but solid: {len(faces_solid_near)} (expected 2: top + bottom)")
        print(f"[Step 2 - Hole check] +X hole empty {'PASS' if len(faces_pos) == 0 else 'MISMATCH'}")
        print(f"[Step 2 - Hole check] -X hole empty {'PASS' if len(faces_neg) == 0 else 'MISMATCH'}")
        print(f"[Step 2 - Hole check] Center solid {'PASS' if len(faces_center) == 2 else 'MISMATCH'}")
        print(f"[Step 2 - Hole check] Near hole solid {'PASS' if len(faces_solid_near) == 2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box must match original rectangle (holes don't change bbox)
        assert abs(bb_f.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb_f.zlen}"
    
        # Box is centered at origin: Z spans [-height/2, +height/2]
        assert abs(bb_f.zmin - (-height / 2)) < TOL, \
            f"Z min: expected {-height/2}, got {bb_f.zmin}"
        assert abs(bb_f.zmax - (height / 2)) < TOL, \
            f"Z max: expected {height/2}, got {bb_f.zmax}"
    
        # Volume: box minus two cylindrical holes
        expected_final_vol = length * width * height - 2 * math.pi * (hole_r ** 2) * height
        assert abs(vol_f - expected_final_vol) / expected_final_vol < 0.02, \
            f"Volume: expected ~{expected_final_vol:.2f}, got {vol_f:.2f}"
    
        # Cylindrical faces: exactly 2 (one per hole)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Total faces: 4 sides + 1 top (with 2 hole loops) + 1 bottom (with 2 hole loops) + 2 cyl = 8
        assert result.faces().size() == 8, \
            f"Total faces: expected 8, got {result.faces().size()}"
    
        # Holes are through-holes: ray through hole center hits 0 faces (empty space)
        solid_f = result.val()
        faces_at_hole_pos = solid_f.facesIntersectedByLine((hole_offset_x, 0, 10), (0, 0, -1))
        faces_at_hole_neg = solid_f.facesIntersectedByLine((-hole_offset_x, 0, 10), (0, 0, -1))
        assert len(faces_at_hole_pos) == 0, \
            f"Ray through +X hole: expected 0 faces (empty), got {len(faces_at_hole_pos)}"
        assert len(faces_at_hole_neg) == 0, \
            f"Ray through -X hole: expected 0 faces (empty), got {len(faces_at_hole_neg)}"
    
        # Solid region at center: ray hits top + bottom = 2 faces
        faces_at_center = solid_f.facesIntersectedByLine((0, 0, 10), (0, 0, -1))
        assert len(faces_at_center) == 2, \
            f"Ray through center (solid): expected 2 faces, got {len(faces_at_center)}"
    
        # Center of mass: box is symmetric → CoM at (0, 0, 0)
        # Holes are symmetric about X=0 and Y=0, so CoM stays at origin
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, \
            f"Center of mass X: expected 0, got {center.x}"
        assert abs(center.y) < TOL, \
            f"Center of mass Y: expected 0, got {center.y}"
        assert abs(center.z) < TOL, \
            f"Center of mass Z: expected 0 (box centered at origin), got {center.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00033624/gpt_generated.stl')
