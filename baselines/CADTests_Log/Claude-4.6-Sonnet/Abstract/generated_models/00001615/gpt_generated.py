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
        cyl_height = 100.0      # main cylinder height
        cyl_radius = 25.0       # main cylinder radius (diameter = 50mm)
        cyl_diameter = cyl_radius * 2  # 50mm
    
        cut_height = cyl_height / 4    # 25mm — 1/4 of height
        cut_diameter = cyl_diameter / 4  # 12.5mm — 1/4 of diameter
        cut_radius = cut_diameter / 2    # 6.25mm
    
        # --- Step 1: Create the base cylinder ---
        # Centered on XY, extending from z=-50 to z=50
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        face_count = result.faces().size()
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Cylinder] Expected BBox: x={cyl_diameter:.2f}, y={cyl_diameter:.2f}, z={cyl_height:.2f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.4f}, Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Base Cylinder] Face count: {face_count} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Base Cylinder] BBox PASS: {abs(bb.xlen - cyl_diameter) < 0.01 and abs(bb.ylen - cyl_diameter) < 0.01 and abs(bb.zlen - cyl_height) < 0.01}")
        print(f"[Step 1 - Base Cylinder] Volume PASS: {abs(vol - expected_vol) / expected_vol < 0.01}")
    
        # --- Step 2: Cut a smaller cylinder from the top ---
        # The cut cylinder is centered at the top of the main cylinder.
        # Main cylinder top is at z = cyl_height/2 = 50.
        # Cut cylinder height = 25mm, so it spans from z=25 to z=50.
        # We place the workplane at the top face and cut downward.
        result = (
            result
            .faces(">Z")          # select top face
            .workplane()          # workplane at top face (z=50)
            .circle(cut_radius)   # circle of cut radius (6.25mm)
            .cutBlind(-cut_height) # cut downward 25mm into the cylinder
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cut_vol = math.pi * cut_radius**2 * cut_height
        expected_vol2 = expected_vol - cut_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - After Cut] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - After Cut] Expected BBox: x={cyl_diameter:.2f}, y={cyl_diameter:.2f}, z={cyl_height:.2f}")
        print(f"[Step 2 - After Cut] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - After Cut] Volume diff: {abs(vol2 - expected_vol2):.4f}")
        print(f"[Step 2 - After Cut] Face count: {face_count2} (expected 5: outer curved, inner curved, top annulus, bottom flat, inner bottom)")
        print(f"[Step 2 - After Cut] Cylindrical faces: {cyl_faces} (expected 2: outer + inner hole)")
        print(f"[Step 2 - After Cut] BBox PASS: {abs(bb2.xlen - cyl_diameter) < 0.01 and abs(bb2.ylen - cyl_diameter) < 0.01 and abs(bb2.zlen - cyl_height) < 0.01}")
        print(f"[Step 2 - After Cut] Volume PASS: {abs(vol2 - expected_vol2) / expected_vol2 < 0.01}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result.val().BoundingBox()
    
        # Bounding box should still match the original cylinder extents
        assert abs(bb_final.xlen - cyl_diameter) < TOL, \
            f"X extent: expected {cyl_diameter}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - cyl_diameter) < TOL, \
            f"Y extent: expected {cyl_diameter}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - cyl_height) < TOL, \
            f"Z extent: expected {cyl_height}, got {bb_final.zlen}"
    
        # Volume: original minus the cut-out cylinder
        vol_final = result.val().Volume()
        expected_final_vol = math.pi * cyl_radius**2 * cyl_height - math.pi * cut_radius**2 * cut_height
        assert abs(vol_final - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected ~{expected_final_vol:.2f}, got {vol_final:.2f}"
    
        # Should have 2 cylindrical faces: outer cylinder wall + inner cut hole wall
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 2, \
            f"Cylindrical faces: expected 2 (outer + inner), got {cyl_face_count}"
    
        # Should have at least 3 planar faces: bottom, top annulus ring, inner cut bottom
        planar_face_count = result.faces("%Plane").size()
        assert planar_face_count >= 3, \
            f"Planar faces: expected >= 3, got {planar_face_count}"
    
        # The cut should be at the top — check that the inner bottom of the cut
        # is at z = cyl_height/2 - cut_height = 50 - 25 = 25
        # by verifying a point inside the cut hole is NOT inside the solid
        # (i.e., the cut was actually made)
        solid = result.val()
        point_in_cut = (0, 0, cyl_height/2 - cut_height/2)  # center of cut region (z=37.5)
        assert not solid.isInside(point_in_cut), \
            f"Point {point_in_cut} should be inside the cut (hollow), but solid reports it as inside"
    
        # A point outside the cut but inside the main cylinder should be inside
        point_in_solid = (0, 0, -(cyl_height/4))  # lower quarter of cylinder (z=-25)
        assert solid.isInside(point_in_solid), \
            f"Point {point_in_solid} should be inside the solid, but it's not"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00001615/gpt_generated.stl')
