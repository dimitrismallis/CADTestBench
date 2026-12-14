import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
    
        # --- Parameters ---
        length = 80.0
        width  = 50.0
        height = 10.0
        hole_diameter = 20.0
        hole_radius   = hole_diameter / 2.0
    
        # ---------------------------------------------------------------
        # Step 1: Create a rectangle sketch and extrude it
        # ---------------------------------------------------------------
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"[Step 1 - Extrude Rectangle]")
        print(f"  BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"  Expected:    x={length:.3f}, y={width:.3f}, z={height:.3f}")
        print(f"  Volume:      {vol:.3f}  (expected: {expected_vol:.3f})")
        print(f"  Face count:  {face_count}  (expected: 6 for a plain box)")
        print(f"  BBox PASS: {abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width) < 0.01 and abs(bb.zlen - height) < 0.01}")
        print(f"  Volume PASS: {abs(vol - expected_vol) < 0.1}")
        print(f"  Faces  PASS: {face_count == 6}")
    
        # ---------------------------------------------------------------
        # Step 2: Add a circular through-hole at the center
        # ---------------------------------------------------------------
        result = result.faces(">Z").workplane().hole(hole_diameter)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * hole_radius**2 * height
        expected_vol2 = expected_vol - hole_vol
        face_count2   = result.faces().size()
        cyl_faces     = result.faces("%Cylinder").size()
        circ_edges    = result.edges("%Circle").size()
        print(f"\n[Step 2 - Circular Hole at Center]")
        print(f"  BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"  Expected:    x={length:.3f}, y={width:.3f}, z={height:.3f}")
        print(f"  Volume:      {vol2:.3f}  (expected: ~{expected_vol2:.3f})")
        print(f"  Face count:  {face_count2}  (expected: 7 — 6 box faces + 1 cylinder)")
        print(f"  Cylindrical faces: {cyl_faces}  (expected: 1)")
        print(f"  Circular edges:    {circ_edges}  (expected: 2 — top & bottom of hole)")
        print(f"  BBox PASS:  {abs(bb2.xlen - length) < 0.01 and abs(bb2.ylen - width) < 0.01 and abs(bb2.zlen - height) < 0.01}")
        print(f"  Volume PASS: {abs(vol2 - expected_vol2) / expected_vol2 < 0.01}")
        print(f"  CylFace PASS: {cyl_faces == 1}")
        print(f"  CircEdge PASS: {circ_edges == 2}")
    
        # ---------------------------------------------------------------
        # Verify hole is at center (0, 0) by checking the cylinder face center
        # ---------------------------------------------------------------
        cyl_face = result.faces("%Cylinder").val()
        cyl_center = cyl_face.Center()
        print(f"\n[Step 2 - Hole Center Check]")
        print(f"  Cylinder face center: ({cyl_center.x:.3f}, {cyl_center.y:.3f}, {cyl_center.z:.3f})")
        print(f"  Expected center:      (0.000, 0.000, {height/2:.3f})")
        print(f"  Center PASS: {abs(cyl_center.x) < 0.01 and abs(cyl_center.y) < 0.01}")
    
        # ---------------------------------------------------------------
        # Final object verification
        # ---------------------------------------------------------------
        TOL = 0.01
        bb_f  = result.val().BoundingBox()
        vol_f = result.val().Volume()
        hole_vol_f     = math.pi * hole_radius**2 * height
        expected_vol_f = length * width * height - hole_vol_f
    
        # Bounding box must still match the original rectangle dimensions
        assert abs(bb_f.xlen - length) < TOL, \
            f"X dimension: expected {length}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"Y dimension: expected {width}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"Z dimension: expected {height}, got {bb_f.zlen:.4f}"
    
        # Volume must account for the removed cylinder
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.01, \
            f"Volume: expected ~{expected_vol_f:.2f}, got {vol_f:.2f}"
    
        # Exactly one cylindrical face (the hole wall)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Exactly 2 circular edges (top and bottom rim of hole)
        assert result.edges("%Circle").size() == 2, \
            f"Circular edges: expected 2, got {result.edges('%Circle').size()}"
    
        # Total face count: 6 box faces + 1 cylinder = 7
        assert result.faces().size() == 7, \
            f"Total faces: expected 7, got {result.faces().size()}"
    
        # Hole must be centered at (0, 0)
        cyl_face_f  = result.faces("%Cylinder").val()
        center_f    = cyl_face_f.Center()
        assert abs(center_f.x) < TOL, \
            f"Hole center X: expected 0, got {center_f.x:.4f}"
        assert abs(center_f.y) < TOL, \
            f"Hole center Y: expected 0, got {center_f.y:.4f}"
    
        # Hole must pass through the solid (check a point inside the hole is NOT inside the solid)
        solid = result.val()
        hole_interior_point = (0.0, 0.0, height / 2.0)   # dead center of hole
        assert not solid.isInside(hole_interior_point), \
            "Hole interior point should NOT be inside the solid — hole may not have been cut"
    
        # A point clearly inside the solid body (away from hole) should be inside
        solid_interior_point = (length / 2.0 - 5.0, width / 2.0 - 5.0, height / 2.0)
        assert solid.isInside(solid_interior_point), \
            "Solid interior point should be inside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670334/gpt_generated.stl')
