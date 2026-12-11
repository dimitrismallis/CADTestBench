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
        length   = 80.0   # X dimension
        width    = 50.0   # Y dimension
        height   = 10.0   # Z dimension (thickness)
        hole_dia = 20.0   # diameter of the circular hole
        hole_r   = hole_dia / 2.0
    
        # --- Step 1: Create the base rectangular box ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"[Step 1 - Base Box] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Box] Expected:    x={length:.2f}, y={width:.2f}, z={height:.2f}")
        print(f"[Step 1 - Base Box] Volume: {vol:.4f} | Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Base Box] Face count: {face_count} | Expected: 6")
        print(f"[Step 1 - Base Box] BBox {'PASS' if abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 1 - Base Box] Volume {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH: volume wrong'}")
        print(f"[Step 1 - Base Box] Faces {'PASS' if face_count == 6 else 'MISMATCH: face count wrong'}")
    
        # --- Step 2: Cut a circular through-hole in the center ---
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_dia)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * hole_r**2 * height
        expected_vol2 = expected_vol - hole_vol
        face_count2 = result.faces().size()
        cyl_faces   = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"\n[Step 2 - Hole] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Hole] Expected:    x={length:.2f}, y={width:.2f}, z={height:.2f}")
        print(f"[Step 2 - Hole] Volume: {vol2:.4f} | Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Hole] Total faces: {face_count2} | Expected: 7")
        print(f"[Step 2 - Hole] Cylindrical faces: {cyl_faces} | Expected: 1")
        print(f"[Step 2 - Hole] Planar faces: {plane_faces} | Expected: 6")
        print(f"[Step 2 - Hole] BBox {'PASS' if abs(bb2.xlen - length) < 0.01 and abs(bb2.ylen - width) < 0.01 and abs(bb2.zlen - height) < 0.01 else 'MISMATCH: bounding box changed unexpectedly'}")
        print(f"[Step 2 - Hole] Volume {'PASS' if abs(vol2 - expected_vol2) < 0.5 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Hole] Cylindrical faces {'PASS' if cyl_faces == 1 else 'MISMATCH: expected 1 cylindrical face'}")
    
        # --- Step 3: Verify hole is centered (center of mass check) ---
        center = result.val().Center()
        print(f"\n[Step 3 - Center Check] Center of mass: ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})")
        print(f"[Step 3 - Center Check] Expected: (0.0000, 0.0000, 0.0000) for symmetric part")
        print(f"[Step 3 - Center Check] {'PASS' if abs(center.x) < 0.01 and abs(center.y) < 0.01 and abs(center.z) < 0.01 else 'MISMATCH: center of mass not at origin'}")
    
        # --- Step 4: Verify hole passes through (facesIntersectedByLine) ---
        shape = result.val()
        # Cast a ray along +Z through the center — should hit 2 faces (top annular + bottom annular)
        faces_hit = shape.facesIntersectedByLine((0, 0, -50), (0, 0, 1))
        print(f"\n[Step 4 - Ray Through Hole] Faces hit by ray through center along Z: {len(faces_hit)}")
        print(f"[Step 4 - Ray Through Hole] Expected: 0 (ray passes through the hole, no solid material)")
    
        # Cast a ray offset from center — should hit top and bottom faces
        faces_hit_offset = shape.facesIntersectedByLine((30, 20, -50), (0, 0, 1))
        print(f"[Step 4 - Ray Offset] Faces hit by offset ray: {len(faces_hit_offset)}")
        print(f"[Step 4 - Ray Offset] Expected: 2 (top and bottom planar faces)")
        print(f"[Step 4 - Ray Offset] {'PASS' if len(faces_hit_offset) == 2 else 'MISMATCH: expected 2 faces for offset ray'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
        hole_vol_f = math.pi * hole_r**2 * height
        expected_vol_f = length * width * height - hole_vol_f
    
        # Bounding box must remain unchanged (hole doesn't change outer dims)
        assert abs(bb_f.xlen - length) < TOL, \
            f"Final X: expected {length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"Final Y: expected {width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"Final Z: expected {height}, got {bb_f.zlen}"
    
        # Volume check (within 0.1% tolerance for floating point)
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.001, \
            f"Final volume: expected ~{expected_vol_f:.4f}, got {vol_f:.4f}"
    
        # Exactly 1 cylindrical face (the hole wall)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Total face count: 4 sides + 1 top annular + 1 bottom annular + 1 cylinder = 7
        assert result.faces().size() == 7, \
            f"Total faces: expected 7, got {result.faces().size()}"
    
        # Planar faces: 4 sides + top + bottom = 6
        assert result.faces("%Plane").size() == 6, \
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Center of mass at origin (symmetric part)
        c = result.val().Center()
        assert abs(c.x) < TOL, f"Center X: expected 0, got {c.x}"
        assert abs(c.y) < TOL, f"Center Y: expected 0, got {c.y}"
        assert abs(c.z) < TOL, f"Center Z: expected 0, got {c.z}"
    
        # Hole is truly through: ray along Z through center hits 0 solid faces
        faces_through = result.val().facesIntersectedByLine((0, 0, -50), (0, 0, 1))
        assert len(faces_through) == 0, \
            f"Ray through hole center: expected 0 faces hit, got {len(faces_through)}"
    
        # Solid material exists away from center: ray offset hits 2 faces
        faces_solid = result.val().facesIntersectedByLine((30, 20, -50), (0, 0, 1))
        assert len(faces_solid) == 2, \
            f"Ray through solid region: expected 2 faces hit, got {len(faces_solid)}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00000633/gpt_generated.stl')
