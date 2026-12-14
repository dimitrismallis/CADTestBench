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
        outer_diameter = 0.702675
        outer_radius   = outer_diameter / 2.0          # 0.351338
        wall_thickness = 0.049281
        inner_radius   = outer_radius - wall_thickness  # 0.302057
        cyl_width      = 0.75                           # height along Z axis
    
        print(f"[Params] outer_radius={outer_radius:.6f}, inner_radius={inner_radius:.6f}")
        print(f"[Params] cyl_width={cyl_width}")
    
        # --- Step 1: Create outer cylinder (axis along Z) ---
        outer_cyl = cq.Workplane("XY").cylinder(cyl_width, outer_radius)
    
        # --- Debug: Step 1 ---
        bb = outer_cyl.val().BoundingBox()
        vol_outer = math.pi * outer_radius**2 * cyl_width
        print(f"[Step 1 - Outer Cyl] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Outer Cyl] Volume: {outer_cyl.val().Volume():.6f} (expected: {vol_outer:.6f})")
        print(f"[Step 1 - Outer Cyl] {'PASS' if abs(bb.zlen - cyl_width) < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Create inner cylinder (to subtract for hollow) ---
        inner_cyl = cq.Workplane("XY").cylinder(cyl_width, inner_radius)
    
        # --- Debug: Step 2 ---
        bb2 = inner_cyl.val().BoundingBox()
        vol_inner = math.pi * inner_radius**2 * cyl_width
        print(f"[Step 2 - Inner Cyl] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Inner Cyl] Volume: {inner_cyl.val().Volume():.6f} (expected: {vol_inner:.6f})")
    
        # --- Step 3: Subtract inner from outer to get hollow cylinder ---
        hollow_cyl = outer_cyl.cut(inner_cyl)
    
        # --- Debug: Step 3 ---
        bb3 = hollow_cyl.val().BoundingBox()
        vol_hollow = vol_outer - vol_inner
        print(f"[Step 3 - Hollow Cyl] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Hollow Cyl] Volume: {hollow_cyl.val().Volume():.6f} (expected: {vol_hollow:.6f})")
        print(f"[Step 3 - Hollow Cyl] Cylindrical faces: {hollow_cyl.faces('%Cylinder').size()} (expected: 2)")
        print(f"[Step 3 - Hollow Cyl] Total faces: {hollow_cyl.faces().size()} (expected: 4)")
        print(f"[Step 3 - Hollow Cyl] {'PASS' if abs(hollow_cyl.val().Volume() - vol_hollow) / vol_hollow < 0.01 else 'MISMATCH'}")
    
        # --- Step 4: Create cutting box ---
        # The box cuts a sector from the hollow cylinder.
        # Box dimensions: outer_diameter (X) x outer_diameter (Y) x cyl_width (Z)
        # Position: start at x=0 (cylinder center), extend to x=+outer_diameter
        # This cuts the right half (+X side) of the cylinder
        # Y: centered at 0 (from -outer_radius to +outer_radius)
        # Z: centered at 0 (from -cyl_width/2 to +cyl_width/2)
        #
        # box(length=X, width=Y, height=Z) in CadQuery
        # We want: xlen=outer_diameter, ylen=outer_diameter, zlen=cyl_width
        # Center the box at (outer_radius, 0, 0) so it spans x=[0, outer_diameter]
        cut_box = (
            cq.Workplane("XY")
            .box(outer_diameter, outer_diameter, cyl_width, centered=True)
            .translate((outer_radius, 0, 0))
        )
    
        # --- Debug: Step 4 ---
        bb4 = cut_box.val().BoundingBox()
        print(f"[Step 4 - Cut Box] BoundingBox: x=[{bb4.xmin:.6f}, {bb4.xmax:.6f}], y=[{bb4.ymin:.6f}, {bb4.ymax:.6f}], z=[{bb4.zmin:.6f}, {bb4.zmax:.6f}]")
        print(f"[Step 4 - Cut Box] xlen={bb4.xlen:.6f}, ylen={bb4.ylen:.6f}, zlen={bb4.zlen:.6f}")
        print(f"[Step 4 - Cut Box] Box x range: [{bb4.xmin:.6f}, {bb4.xmax:.6f}] (should start at ~0)")
        print(f"[Step 4 - Cut Box] Cylinder x range: [{-outer_radius:.6f}, {outer_radius:.6f}]")
        overlap_x = min(bb4.xmax, outer_radius) - max(bb4.xmin, -outer_radius)
        print(f"[Step 4 - Cut Box] X overlap with cylinder: {overlap_x:.6f} (should be > 0)")
        print(f"[Step 4 - Cut Box] {'PASS' if overlap_x > 0 else 'MISMATCH: no overlap'}")
    
        # --- Step 5: Cut the box from the hollow cylinder ---
        result = hollow_cyl.cut(cut_box)
    
        # --- Debug: Step 5 ---
        bb5 = result.val().BoundingBox()
        vol_result = result.val().Volume()
        print(f"[Step 5 - Final Cut] BoundingBox: x=[{bb5.xmin:.6f}, {bb5.xmax:.6f}], y=[{bb5.ymin:.6f}, {bb5.ymax:.6f}], z=[{bb5.zmin:.6f}, {bb5.zmax:.6f}]")
        print(f"[Step 5 - Final Cut] xlen={bb5.xlen:.6f}, ylen={bb5.ylen:.6f}, zlen={bb5.zlen:.6f}")
        print(f"[Step 5 - Final Cut] Volume: {vol_result:.6f} (hollow was: {vol_hollow:.6f})")
        print(f"[Step 5 - Final Cut] Volume reduced: {vol_result < vol_hollow}")
        print(f"[Step 5 - Final Cut] Total faces: {result.faces().size()}")
        print(f"[Step 5 - Final Cut] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Step 5 - Final Cut] Planar faces: {result.faces('%Plane').size()}")
        print(f"[Step 5 - Final Cut] {'PASS' if vol_result < vol_hollow else 'MISMATCH: volume not reduced'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        bb_final = result.val().BoundingBox()
    
        # Z extent should still be cyl_width (0.75) - cut doesn't affect Z
        assert abs(bb_final.zlen - cyl_width) < TOL, \
            f"Z extent: expected {cyl_width}, got {bb_final.zlen}"
    
        # Y extent should be approximately outer_diameter (cut doesn't affect Y extent)
        assert abs(bb_final.ylen - outer_diameter) < TOL, \
            f"Y extent: expected ~{outer_diameter}, got {bb_final.ylen}"
    
        # X extent should be less than outer_diameter (right side was cut)
        assert bb_final.xlen < outer_diameter + TOL, \
            f"X extent: expected < {outer_diameter}, got {bb_final.xlen}"
    
        # The left side (-X) should be intact at -outer_radius
        assert abs(bb_final.xmin - (-outer_radius)) < TOL, \
            f"xmin should be ~{-outer_radius:.6f}, got {bb_final.xmin:.6f}"
    
        # The cut removes the +X side, so xmax should be ~0 (at the cut plane)
        assert bb_final.xmax <= outer_radius + TOL, \
            f"xmax should be <= {outer_radius:.6f}, got {bb_final.xmax:.6f}"
    
        # Volume should be less than hollow cylinder (material was removed)
        assert result.val().Volume() < vol_hollow, \
            f"Volume should be less than hollow cylinder {vol_hollow:.6f}, got {result.val().Volume():.6f}"
    
        # Volume should be positive
        assert result.val().Volume() > 0, \
            f"Volume should be positive, got {result.val().Volume():.6f}"
    
        # Should have cylindrical faces (inner and outer arcs remain)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 2, \
            f"Expected at least 2 cylindrical faces, got {cyl_face_count}"
    
        # Should have planar faces (top, bottom, and cut faces)
        planar_face_count = result.faces("%Plane").size()
        assert planar_face_count >= 4, \
            f"Expected at least 4 planar faces, got {planar_face_count}"
    
        print("\n[Final Verification] All assertions PASSED!")
        print(f"[Final] Volume: {result.val().Volume():.6f}")
        print(f"[Final] BBox: x={bb_final.xlen:.6f}, y={bb_final.ylen:.6f}, z={bb_final.zlen:.6f}")
        print(f"[Final] Cylindrical faces: {cyl_face_count}, Planar faces: {planar_face_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00995686/gpt_generated.stl')
