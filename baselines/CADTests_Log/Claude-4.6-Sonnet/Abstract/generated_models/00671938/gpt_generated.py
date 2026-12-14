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
        r1 = 8.0          # radius of both circles
        cx1 = -5.0        # center x of circle 1
        cx2 = 5.0         # center x of circle 2
        cy = 0.0          # center y (both on x-axis)
        extrude_h = 10.0  # extrusion height
    
        # --- Step 1: Create a Sketch with two overlapping circles ---
        # Circle 1 centered at (-5, 0), Circle 2 centered at (5, 0), both radius 8
        # They overlap because distance between centers (10) < sum of radii (16)
        s = (
            cq.Sketch()
            .circle(r1, mode="a")                          # circle 1 at origin (0,0)
            .push([(cx2 - cx1, cy)])                       # push offset for circle 2
            .circle(r1, mode="a")                          # circle 2 at (10, 0) relative
            .reset()
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Sketch] Two overlapping circles created")
        print(f"[Step 1 - Sketch] Circle 1: center=({cx1}, {cy}), radius={r1}")
        print(f"[Step 1 - Sketch] Circle 2: center=({cx2}, {cy}), radius={r1}")
        print(f"[Step 1 - Sketch] Distance between centers: {abs(cx2 - cx1):.2f} (< 2*r={2*r1:.2f}, so they overlap)")
        overlap = abs(cx2 - cx1) < 2 * r1
        print(f"[Step 1 - Sketch] Circles overlap: {overlap} {'PASS' if overlap else 'MISMATCH: circles do not overlap'}")
    
        # --- Step 2: Extrude the sketch ---
        result = (
            cq.Workplane("XY")
            .placeSketch(s)
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 2 - Extrude] ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 2 - Extrude] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
    
        # Expected bounding box:
        # The sketch is built with circle1 at (0,0) and circle2 at (10,0)
        # So x spans from 0-8=-8 to 10+8=18, y spans from -8 to 8
        expected_xlen = (cx2 - cx1) + 2 * r1   # 10 + 16 = 26 (but circle1 at origin, circle2 at +10)
        expected_ylen = 2 * r1                  # 16
        expected_zlen = extrude_h               # 10
        print(f"[Step 2 - Extrude] Expected approx: xlen~{expected_xlen:.2f}, ylen~{expected_ylen:.2f}, zlen~{expected_zlen:.2f}")
    
        vol = result.val().Volume()
        # Volume of union of two overlapping circles extruded
        # Area of union = 2 * pi * r^2 - intersection_area
        # intersection area of two circles: 2*r^2*arccos(d/(2r)) - (d/2)*sqrt(4r^2-d^2)
        d = abs(cx2 - cx1)  # distance between centers = 10
        intersection_area = 2 * r1**2 * math.acos(d / (2 * r1)) - (d / 2) * math.sqrt(4 * r1**2 - d**2)
        union_area = 2 * math.pi * r1**2 - intersection_area
        expected_vol = union_area * extrude_h
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Volume match: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.05 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # Two overlapping circles extruded: expect top face, bottom face, and curved side faces
        # The union of two overlapping circles has 1 outer boundary → top=1, bottom=1, side=1 curved face
        # But CadQuery may split into multiple faces
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()}")
    
        solid_count = result.solids().size()
        print(f"[Step 2 - Extrude] Solid count: {solid_count} (expected: 1)")
        print(f"[Step 2 - Extrude] {'PASS' if solid_count == 1 else 'MISMATCH: expected 1 solid'}")
    
        # --- Final object verification ---
        TOL = 0.5  # tolerance for bounding box checks
    
        # 1. Single solid
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        # 2. Bounding box Z height matches extrusion
        bb = result.val().BoundingBox()
        assert abs(bb.zlen - extrude_h) < TOL, \
            f"Z height: expected {extrude_h}, got {bb.zlen:.3f}"
    
        # 3. Y extent matches 2 * radius (both circles have same radius, centered on x-axis)
        assert abs(bb.ylen - 2 * r1) < TOL, \
            f"Y extent: expected {2*r1:.2f}, got {bb.ylen:.3f}"
    
        # 4. X extent: circle1 at origin (r=8 → xmin=-8), circle2 at x=10 (r=8 → xmax=18) → xlen=26
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"X extent: expected {expected_xlen:.2f}, got {bb.xlen:.3f}"
    
        # 5. Volume check (within 5%)
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.05, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f}"
    
        # 6. Has cylindrical faces (from the circular cross-sections)
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces >= 1, \
            f"Expected at least 1 cylindrical face, got {cyl_faces}"
    
        # 7. Has planar top and bottom faces
        planar_faces = result.faces('%Plane').size()
        assert planar_faces >= 2, \
            f"Expected at least 2 planar faces (top + bottom), got {planar_faces}"
    
        # 8. Z spans from 0 to extrude_h
        assert abs(bb.zmin) < TOL, \
            f"Z min: expected ~0, got {bb.zmin:.3f}"
        assert abs(bb.zmax - extrude_h) < TOL, \
            f"Z max: expected ~{extrude_h}, got {bb.zmax:.3f}"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00671938/gpt_generated.stl')
