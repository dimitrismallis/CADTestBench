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
        height = 0.75
        outer_radius = 0.078575 / 2.0   # 0.0392875
        inner_radius = 0.058318 / 2.0   # 0.029159
        cut_diameter = 0.078654
        cut_radius = cut_diameter / 2.0  # 0.039327
    
        print(f"[Params] height={height}, outer_r={outer_radius:.6f}, inner_r={inner_radius:.6f}")
        print(f"[Params] cut_radius={cut_radius:.6f}")
    
        # --- Step 1: Create hollow cylinder (tube) ---
        # Use cylinder() which centers at z=0, spanning z=-0.375 to z=+0.375
        # Then subtract inner cylinder to create hollow tube
        outer_cyl = cq.Workplane("XY").cylinder(height, outer_radius)
        inner_cyl = cq.Workplane("XY").cylinder(height, inner_radius)
    
        # Use Shape-level boolean to ensure correct result
        tube_shape = outer_cyl.val().cut(inner_cyl.val())
        tube = cq.Workplane("XY").add(tube_shape)
    
        # --- Debug: Step 1 ---
        bb = tube.val().BoundingBox()
        vol_outer = math.pi * outer_radius**2 * height
        vol_inner = math.pi * inner_radius**2 * height
        expected_vol = vol_outer - vol_inner
        actual_vol = tube.val().Volume()
        print(f"[Step 1 - Tube] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Tube] zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
        print(f"[Step 1 - Tube] Volume: {actual_vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 1 - Tube] {'PASS' if abs(actual_vol - expected_vol)/expected_vol < 0.01 else 'MISMATCH: volume wrong'}")
        cyl_faces = tube.faces("%Cylinder").size()
        print(f"[Step 1 - Tube] Cylindrical faces: {cyl_faces} (expected: 2)")
        print(f"[Step 1 - Tube] Total faces: {tube.faces().size()} (expected: 4)")
    
        # --- Step 2: Create semi-circular cutter ---
        # A half-cylinder with radius=cut_radius, oriented along Z axis
        # Centered at z=0 (mid-height of tube), spanning z=-cut_radius to z=+cut_radius
        # The flat face of the half-cylinder is at y=0, curved part in y>0 region
    
        cut_height = 2 * cut_radius  # total height of cutter along Z
    
        # Full cylinder cutter centered at z=0
        full_cyl_cutter = cq.Workplane("XY").cylinder(cut_height, cut_radius)
    
        # Box to keep only y >= 0 half (flat face at y=0, extends in +y direction)
        # centered in X and Z, starts at y=0
        half_box = (
            cq.Workplane("XY")
            .box(
                3 * cut_radius,    # x: wider than cylinder
                cut_radius,         # y: half the cylinder (positive side)
                3 * cut_radius,     # z: taller than cylinder
                centered=(True, False, True)  # center in x and z, start at y=0
            )
        )
    
        # Debug: check half_box
        bb_hb = half_box.val().BoundingBox()
        print(f"[Step 2a - HalfBox] ymin={bb_hb.ymin:.6f}, ymax={bb_hb.ymax:.6f}")
        print(f"[Step 2a - HalfBox] zmin={bb_hb.zmin:.6f}, zmax={bb_hb.zmax:.6f}")
    
        # Intersect at Shape level to get semi-cylinder
        semi_cyl_shape = full_cyl_cutter.val().intersect(half_box.val())
    
        # --- Debug: Step 2 ---
        bb2 = semi_cyl_shape.BoundingBox()
        vol2 = semi_cyl_shape.Volume()
        expected_semi_vol = 0.5 * math.pi * cut_radius**2 * cut_height
        print(f"[Step 2 - SemiCut] BBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - SemiCut] ymin={bb2.ymin:.6f}, ymax={bb2.ymax:.6f}")
        print(f"[Step 2 - SemiCut] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f}")
        print(f"[Step 2 - SemiCut] Volume: {vol2:.8f}, Expected: {expected_semi_vol:.8f}")
        print(f"[Step 2 - SemiCut] {'PASS' if abs(vol2 - expected_semi_vol)/expected_semi_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Verify intersection between tube and semi-cutter ---
        tube_shape = tube.val()
        intersection = tube_shape.intersect(semi_cyl_shape)
        int_vol = intersection.Volume()
        print(f"[Step 3 - Intersection] Volume of tube ∩ semi_cut: {int_vol:.8f}")
        print(f"[Step 3 - Intersection] {'PASS - intersection exists' if int_vol > 1e-10 else 'MISMATCH - no intersection!'}")
    
        # --- Step 4: Apply the semi-circular cut using Shape.cut() ---
        result_shape = tube_shape.cut(semi_cyl_shape)
        vol4 = result_shape.Volume()
        print(f"[Step 4 - After Shape cut] Volume: {vol4:.8f}")
        print(f"[Step 4 - After Shape cut] Volume < tube: {'PASS' if vol4 < actual_vol else 'MISMATCH'}")
        print(f"[Step 4 - After Shape cut] Volume reduction: {actual_vol - vol4:.8f} (should equal intersection vol: {int_vol:.8f})")
    
        # Wrap back in Workplane
        result = cq.Workplane("XY").add(result_shape)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4_wp = result.val().Volume()
        print(f"[Step 4 - After cut WP] BoundingBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - After cut WP] zmin={bb4.zmin:.6f}, zmax={bb4.zmax:.6f}")
        print(f"[Step 4 - After cut WP] Volume: {vol4_wp:.8f}")
        faces4 = result.faces().size()
        print(f"[Step 4 - After cut WP] Total faces: {faces4}")
        cyl_faces4 = result.faces("%Cylinder").size()
        print(f"[Step 4 - After cut WP] Cylindrical faces: {cyl_faces4}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_final = result.val().BoundingBox()
    
        # Bounding box: x should be ~outer_diameter, z should be ~height
        assert abs(bb_final.xlen - 2*outer_radius) < TOL, \
            f"X bbox: expected {2*outer_radius:.6f}, got {bb_final.xlen:.6f}"
        assert abs(bb_final.zlen - height) < TOL, \
            f"Z bbox: expected {height:.6f}, got {bb_final.zlen:.6f}"
    
        # Y bbox: the semi-circle cut removes the y>0 portion of the tube wall
        # at mid-height, so ylen should still be ~outer_diameter (cut only at mid-height)
        assert bb_final.ylen > 0, f"Y bbox must be positive, got {bb_final.ylen:.6f}"
        assert bb_final.ylen <= 2 * outer_radius + TOL, \
            f"Y bbox should not exceed outer diameter: got {bb_final.ylen:.6f}"
    
        # Volume should be less than the tube volume (material was removed)
        vol_final = result.val().Volume()
        assert vol_final < actual_vol, \
            f"Volume after cut should be less than tube volume: {vol_final:.8f} vs {actual_vol:.8f}"
        assert vol_final > 0, f"Volume must be positive, got {vol_final:.8f}"
    
        # Volume reduction should match intersection volume
        vol_reduction = actual_vol - vol_final
        assert abs(vol_reduction - int_vol) / int_vol < 0.05, \
            f"Volume reduction {vol_reduction:.8f} should match intersection {int_vol:.8f}"
    
        # Should have cylindrical faces (inner and outer cylinder surfaces)
        assert result.faces("%Cylinder").size() >= 2, \
            f"Expected at least 2 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        # The object should be centered at z=0 (mid-height of tube)
        center = result.val().CenterOfBoundBox()
        assert abs(center.z) < TOL, \
            f"Center Z should be at 0, got {center.z:.4f}"
    
        # The semi-circle cut should have removed material from the y>0 side at mid-height
        # Check that a point in the tube wall at y>0, z=0 is NOT inside the result
        test_pt_removed = cq.Vector(0, (inner_radius + outer_radius) / 2, 0)
        assert not result_shape.isInside(test_pt_removed), \
            f"Point at mid-height y>0 should have been removed by the cut"
    
        # Check that a point in the tube wall at y<0, z=0 IS still inside the result
        test_pt_kept = cq.Vector(0, -(inner_radius + outer_radius) / 2, 0)
        assert result_shape.isInside(test_pt_kept), \
            f"Point at mid-height y<0 should still be inside the tube"
    
        print(f"[Final] All assertions passed!")
        print(f"[Final] Volume: {vol_final:.8f}")
        print(f"[Final] BBox: {bb_final.xlen:.6f} x {bb_final.ylen:.6f} x {bb_final.zlen:.6f}")
        print(f"[Final] Cylindrical faces: {result.faces('%Cylinder').size()}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520402/gpt_generated.stl')
