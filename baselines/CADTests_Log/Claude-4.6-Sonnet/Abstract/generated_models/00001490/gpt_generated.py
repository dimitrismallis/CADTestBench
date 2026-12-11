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
        cyl_radius   = 40.0   # large cylinder radius (diameter=80)
        cyl_height   = 30.0   # height (diameter 80 > height 30)
        hole_radius  =  5.0   # small cutout radius (diameter=10)
    
        # --- Step 1: Create the large cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        face_count = result.faces().size()
        print(f"[Step 1 - Large Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Large Cylinder] Expected BBox: x={2*cyl_radius:.2f}, y={2*cyl_radius:.2f}, z={cyl_height:.2f}")
        print(f"[Step 1 - Large Cylinder] Volume: {vol:.4f}, Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Large Cylinder] Face count: {face_count} (expected 3: top, bottom, curved side)")
        print(f"[Step 1 - Large Cylinder] BBox PASS" if (
            abs(bb.xlen - 2*cyl_radius) < 0.1 and
            abs(bb.ylen - 2*cyl_radius) < 0.1 and
            abs(bb.zlen - cyl_height)   < 0.1
        ) else "[Step 1 - Large Cylinder] BBox MISMATCH")
        print(f"[Step 1 - Large Cylinder] Volume PASS" if abs(vol - expected_vol) / expected_vol < 0.01
              else f"[Step 1 - Large Cylinder] Volume MISMATCH")
        print(f"[Step 1 - Large Cylinder] Faces PASS" if face_count == 3
              else f"[Step 1 - Large Cylinder] Faces MISMATCH (got {face_count})")
    
        # --- Step 2: Add small circular cutout at center, through full height ---
        result = (
            result
            .faces(">Z").workplane()
            .hole(hole_radius * 2)   # hole() takes diameter
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * hole_radius**2 * cyl_height
        expected_vol2 = expected_vol - hole_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Cutout] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cutout] Expected BBox: x={2*cyl_radius:.2f}, y={2*cyl_radius:.2f}, z={cyl_height:.2f}")
        print(f"[Step 2 - Cutout] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Cutout] Total face count: {face_count2} (expected 4: top annulus, bottom annulus, outer cyl, inner cyl)")
        print(f"[Step 2 - Cutout] Cylindrical faces: {cyl_faces} (expected 2: outer + inner)")
        print(f"[Step 2 - Cutout] BBox PASS" if (
            abs(bb2.xlen - 2*cyl_radius) < 0.1 and
            abs(bb2.ylen - 2*cyl_radius) < 0.1 and
            abs(bb2.zlen - cyl_height)   < 0.1
        ) else "[Step 2 - Cutout] BBox MISMATCH")
        print(f"[Step 2 - Cutout] Volume PASS" if abs(vol2 - expected_vol2) / expected_vol2 < 0.01
              else f"[Step 2 - Cutout] Volume MISMATCH")
        print(f"[Step 2 - Cutout] Faces PASS" if face_count2 == 4
              else f"[Step 2 - Cutout] Faces MISMATCH (got {face_count2})")
        print(f"[Step 2 - Cutout] Cyl faces PASS" if cyl_faces == 2
              else f"[Step 2 - Cutout] Cyl faces MISMATCH (got {cyl_faces})")
    
        # --- Step 3: Verify hole goes through by checking intersected faces along Z axis ---
        shape = result.val()
        # Check a point at center — should be OUTSIDE (inside the hole)
        center_inside_hole = shape.isInside((0, 0, 0))
        # Check a point at mid-radius — should be INSIDE the solid
        mid_solid_inside = shape.isInside((cyl_radius / 2, 0, 0))
        print(f"\n[Step 3 - Hole verification]")
        print(f"[Step 3] Point at center (0,0,0) inside solid: {center_inside_hole} (expected False — it's the hole)")
        print(f"[Step 3] Point at mid-radius ({cyl_radius/2:.1f},0,0) inside solid: {mid_solid_inside} (expected True)")
        print(f"[Step 3] Hole through-check PASS" if (not center_inside_hole and mid_solid_inside)
              else "[Step 3] Hole through-check MISMATCH")
    
        # Check faces intersected by a vertical line through center
        faces_along_z = shape.facesIntersectedByLine((0, 0, -100), (0, 0, 1))
        print(f"[Step 3] Faces intersected by vertical line through center: {len(faces_along_z)} (expected 0 — hole is open)")
    
        # --- Final object verification ---
        TOL = 0.1
        bb_f = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_f.xlen - 2*cyl_radius) < TOL, \
            f"BBox X: expected {2*cyl_radius}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - 2*cyl_radius) < TOL, \
            f"BBox Y: expected {2*cyl_radius}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - cyl_height) < TOL, \
            f"BBox Z: expected {cyl_height}, got {bb_f.zlen}"
    
        # Diameter > height
        assert 2*cyl_radius > cyl_height, \
            f"Diameter ({2*cyl_radius}) should be greater than height ({cyl_height})"
    
        # Volume check
        solid_vol   = math.pi * cyl_radius**2 * cyl_height
        cutout_vol  = math.pi * hole_radius**2 * cyl_height
        exp_vol     = solid_vol - cutout_vol
        actual_vol  = result.val().Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 0.01, \
            f"Volume: expected ~{exp_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 4 faces (top annulus, bottom annulus, outer cylinder, inner cylinder)
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
    
        # Cylindrical faces: 2 (outer + inner/hole)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Planar faces: 2 (top and bottom annuli)
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Hole is truly through: center point should NOT be inside solid
        assert not result.val().isInside((0, 0, 0)), \
            "Center point (0,0,0) should be outside solid (inside hole)"
    
        # Mid-radius point should be inside solid
        assert result.val().isInside((cyl_radius / 2, 0, 0)), \
            f"Point at mid-radius ({cyl_radius/2}, 0, 0) should be inside solid"
    
        # Circular edges: top outer, top inner, bottom outer, bottom inner = 4
        circ_edges = result.edges("%Circle").size()
        assert circ_edges == 4, \
            f"Circular edges: expected 4, got {circ_edges}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00001490/gpt_generated.stl')
