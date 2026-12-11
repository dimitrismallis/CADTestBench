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
        cyl_height = 1.5
        cyl_diameter = 0.6
        cyl_radius = cyl_diameter / 2.0  # 0.3
    
        cut_length = 0.235   # ~1/4 of diameter
        cut_width  = 0.6     # equal to diameter
        cut_height = 0.292   # ~1/5 of cylinder height
    
        # Cylinder is centered at origin: z goes from -0.75 to +0.75
        cyl_top_z = cyl_height / 2.0  # 0.75
    
        # Cut box center: top of box at cyl_top_z, extends downward
        cut_center_z = cyl_top_z - cut_height / 2.0  # 0.75 - 0.146 = 0.604
    
        # --- Step 1: Create the base cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Cylinder] Expected BBox: x={cyl_diameter:.4f}, y={cyl_diameter:.4f}, z={cyl_height:.4f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Cylinder] Faces: {result.faces().size()} (expected: 3 for cylinder: top, bottom, side)")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb.xlen - cyl_diameter) < 0.01 and abs(bb.ylen - cyl_diameter) < 0.01 and abs(bb.zlen - cyl_height) < 0.01 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 2: Create the rectangular cut box and subtract it ---
        # Box centered at (0, 0, cut_center_z), dimensions: cut_length x cut_width x cut_height
        cut_box = cq.Workplane("XY").box(cut_length, cut_width, cut_height, centered=True)
        # Translate the cut box so its top aligns with cylinder top
        cut_box = cut_box.translate((0, 0, cut_center_z))
    
        # --- Debug: Step 2a - Cut box ---
        bb_cut = cut_box.val().BoundingBox()
        print(f"\n[Step 2a - Cut Box] BoundingBox: x={bb_cut.xlen:.4f}, y={bb_cut.ylen:.4f}, z={bb_cut.zlen:.4f}")
        print(f"[Step 2a - Cut Box] Expected: x={cut_length:.4f}, y={cut_width:.4f}, z={cut_height:.4f}")
        print(f"[Step 2a - Cut Box] Z range: zmin={bb_cut.zmin:.4f}, zmax={bb_cut.zmax:.4f}")
        print(f"[Step 2a - Cut Box] Expected Z range: zmin={cyl_top_z - cut_height:.4f}, zmax={cyl_top_z:.4f}")
        print(f"[Step 2a - Cut Box] {'PASS' if abs(bb_cut.xlen - cut_length) < 0.01 and abs(bb_cut.ylen - cut_width) < 0.01 and abs(bb_cut.zlen - cut_height) < 0.01 else 'MISMATCH: cut box dimensions wrong'}")
    
        # Perform the cut
        result = result.cut(cut_box)
    
        # --- Debug: Step 2b - After cut ---
        bb = result.val().BoundingBox()
        vol_after = result.val().Volume()
        cut_vol = cut_length * cut_width * cut_height
        # The actual removed volume is the intersection of the box with the cylinder
        # Since cut_width = diameter and cut_length < diameter, the box is fully inside cylinder in Y
        # but in X, cut_length=0.235 < diameter=0.6, so the box is fully inside the cylinder
        # Intersection volume ≈ cut_length * cut_width * cut_height (box is inside cylinder)
        # Actually need to check: box Y extent = 0.6 = diameter, so box edges in Y touch cylinder boundary
        # Box X extent = 0.235, centered at x=0, so x goes from -0.1175 to +0.1175 (inside radius 0.3)
        # So the entire box is inside the cylinder -> removed volume = cut_length * cut_width * cut_height
        expected_vol_after = expected_vol - cut_vol
        print(f"\n[Step 2b - After Cut] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2b - After Cut] Volume: {vol_after:.6f}")
        print(f"[Step 2b - After Cut] Expected approx volume: {expected_vol_after:.6f}")
        print(f"[Step 2b - After Cut] Faces: {result.faces().size()}")
        print(f"[Step 2b - After Cut] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Step 2b - After Cut] Planar faces: {result.faces('%Plane').size()}")
        print(f"[Step 2b - After Cut] Z range: zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}")
        print(f"[Step 2b - After Cut] {'PASS' if abs(bb.zmax - cyl_top_z) < 0.01 and abs(bb.zmin - (-cyl_top_z)) < 0.01 else 'MISMATCH: Z range wrong after cut'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result.val().BoundingBox()
    
        # Bounding box: overall shape should still fit within cylinder bounding box
        assert abs(bb_final.xlen - cyl_diameter) < TOL, \
            f"X extent: expected ~{cyl_diameter}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - cyl_diameter) < TOL, \
            f"Y extent: expected ~{cyl_diameter}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - cyl_height) < TOL, \
            f"Z extent: expected ~{cyl_height}, got {bb_final.zlen}"
    
        # Z range: cylinder centered at origin
        assert abs(bb_final.zmax - cyl_top_z) < TOL, \
            f"Z max: expected {cyl_top_z}, got {bb_final.zmax}"
        assert abs(bb_final.zmin - (-cyl_top_z)) < TOL, \
            f"Z min: expected {-cyl_top_z}, got {bb_final.zmin}"
    
        # Volume: should be less than full cylinder (cut was made)
        full_cyl_vol = math.pi * cyl_radius**2 * cyl_height
        assert result.val().Volume() < full_cyl_vol, \
            f"Volume should be less than full cylinder ({full_cyl_vol:.6f}), got {result.val().Volume():.6f}"
    
        # Volume: cut volume should be approximately cut_length * cut_width * cut_height
        # (since the box fits inside the cylinder)
        actual_removed = full_cyl_vol - result.val().Volume()
        expected_removed = cut_length * cut_width * cut_height
        assert abs(actual_removed - expected_removed) / expected_removed < 0.05, \
            f"Removed volume: expected ~{expected_removed:.6f}, actual removed {actual_removed:.6f}"
    
        # Should have at least 1 cylindrical face (the curved side of the cylinder)
        assert result.faces('%Cylinder').size() >= 1, \
            f"Expected at least 1 cylindrical face, got {result.faces('%Cylinder').size()}"
    
        # Should have planar faces: bottom circle + rectangular cut faces + partial top faces
        assert result.faces('%Plane').size() >= 4, \
            f"Expected at least 4 planar faces, got {result.faces('%Plane').size()}"
    
        # The cut should be at the top: check that a point inside the cut region is NOT inside the solid
        # Cut region center: (0, 0, 0.75 - 0.146) = (0, 0, 0.604) — this is inside the cut
        cut_interior_point = (0, 0, cyl_top_z - cut_height / 2.0)
        assert not result.val().isInside(cut_interior_point), \
            f"Point {cut_interior_point} should be outside (in the cut), but is inside the solid"
    
        # A point well below the cut should still be inside the cylinder
        interior_point = (0, 0, 0.0)
        assert result.val().isInside(interior_point), \
            f"Point {interior_point} should be inside the solid, but is not"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00001615/gpt_generated.stl')
