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
        outer_size   = 80.0   # outer square side length
        outer_radius = 8.0    # outer corner fillet radius
        inner_size   = 70.0   # inner square side length
        inner_radius = 6.0    # inner corner fillet radius
        extrude_h    = 40.0   # extrusion height
        cut_depth    = 35.0   # inner cut depth (leaves 5mm base)
    
        # ---------------------------------------------------------------
        # Step 1: Outer rounded-square solid
        # Build outer profile using fluent API: rect + fillet edges
        # ---------------------------------------------------------------
        outer_solid = (
            cq.Workplane("XY")
            .rect(outer_size, outer_size)
            .extrude(extrude_h)
            .edges("|Z")
            .fillet(outer_radius)
        )
    
        # --- Debug: Step 1 ---
        bb = outer_solid.val().BoundingBox()
        vol = outer_solid.val().Volume()
        face_count = outer_solid.faces().size()
        print(f"[Step 1 - Outer solid] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer solid] Expected approx: x≈{outer_size}, y≈{outer_size}, z={extrude_h}")
        print(f"[Step 1 - Outer solid] Volume: {vol:.2f}")
        print(f"[Step 1 - Outer solid] Face count: {face_count}")
        cyl_outer = outer_solid.faces("%Cylinder").size()
        print(f"[Step 1 - Outer solid] Cylindrical faces: {cyl_outer} (expected 4 for 4 rounded vertical edges)")
        print(f"[Step 1 - Outer solid] Z extent: {'PASS' if abs(bb.zlen - extrude_h) < 0.1 else 'MISMATCH'}")
        print(f"[Step 1 - Outer solid] X extent: {'PASS' if abs(bb.xlen - outer_size) < 0.1 else 'MISMATCH'}")
    
        # ---------------------------------------------------------------
        # Step 2: Inner rounded-square cutter solid (separate body)
        # Build inner profile: rect + fillet vertical edges, height = cut_depth
        # Position it so it cuts from the top down to cut_depth
        # The cutter sits from z=(extrude_h - cut_depth) to z=extrude_h
        # ---------------------------------------------------------------
        inner_cutter = (
            cq.Workplane("XY")
            .workplane(offset=extrude_h - cut_depth)   # start at z = 5mm (base floor thickness)
            .rect(inner_size, inner_size)
            .extrude(cut_depth)
            .edges("|Z")
            .fillet(inner_radius)
        )
    
        # --- Debug: Step 2 ---
        bb_c = inner_cutter.val().BoundingBox()
        vol_c = inner_cutter.val().Volume()
        print(f"[Step 2 - Inner cutter] BoundingBox: x={bb_c.xlen:.2f}, y={bb_c.ylen:.2f}, z={bb_c.zlen:.2f}")
        print(f"[Step 2 - Inner cutter] z range: [{bb_c.zmin:.2f}, {bb_c.zmax:.2f}]")
        print(f"[Step 2 - Inner cutter] Expected z range: [{extrude_h - cut_depth:.2f}, {extrude_h:.2f}]")
        print(f"[Step 2 - Inner cutter] Volume: {vol_c:.2f}")
        cyl_inner = inner_cutter.faces("%Cylinder").size()
        print(f"[Step 2 - Inner cutter] Cylindrical faces: {cyl_inner} (expected 4)")
        print(f"[Step 2 - Inner cutter] Z extent: {'PASS' if abs(bb_c.zlen - cut_depth) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Inner cutter] X extent: {'PASS' if abs(bb_c.xlen - inner_size) < 0.1 else 'MISMATCH'}")
    
        # ---------------------------------------------------------------
        # Step 3: Boolean cut — subtract inner cutter from outer solid
        # ---------------------------------------------------------------
        result = outer_solid.cut(inner_cutter)
    
        # --- Debug: Step 3 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - After cut] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 3 - After cut] Volume: {vol2:.2f} (was {vol:.2f})")
        print(f"[Step 3 - After cut] Face count: {face_count2}")
        print(f"[Step 3 - After cut] Cylindrical faces: {cyl_faces} (expected >= 8)")
        print(f"[Step 3 - After cut] Volume reduced: {'PASS' if vol2 < vol else 'MISMATCH'}")
        print(f"[Step 3 - After cut] Z extent unchanged: {'PASS' if abs(bb2.zlen - extrude_h) < 0.1 else 'MISMATCH'}")
    
        # ---------------------------------------------------------------
        # Step 4: Verify hollow interior
        # ---------------------------------------------------------------
        solid_shape = result.val()
    
        # Point inside the cavity (center, mid-height of cut region)
        cavity_z = (extrude_h - cut_depth) + cut_depth / 2   # z = 5 + 17.5 = 22.5
        cavity_point = (0.0, 0.0, cavity_z)
        # Point inside the wall material (near outer edge, mid-height)
        wall_point = (outer_size / 2 - 2.0, 0.0, extrude_h / 2)
        # Point inside the base floor (center, 2.5mm from bottom)
        base_point = (0.0, 0.0, 2.5)
    
        inside_cavity = solid_shape.isInside(cavity_point)
        inside_wall   = solid_shape.isInside(wall_point)
        inside_base   = solid_shape.isInside(base_point)
    
        print(f"[Step 4 - Hollow check] Cavity point {cavity_point}: isInside={inside_cavity} (expected False)")
        print(f"[Step 4 - Hollow check] Wall point   {wall_point}: isInside={inside_wall} (expected True)")
        print(f"[Step 4 - Hollow check] Base point   {base_point}: isInside={inside_base} (expected True)")
        print(f"[Step 4 - Hollow check] Cavity hollow: {'PASS' if not inside_cavity else 'MISMATCH'}")
        print(f"[Step 4 - Hollow check] Wall solid:    {'PASS' if inside_wall else 'MISMATCH'}")
        print(f"[Step 4 - Hollow check] Base solid:    {'PASS' if inside_base else 'MISMATCH'}")
    
        # ---------------------------------------------------------------
        # Final object verification
        # ---------------------------------------------------------------
        TOL = 0.5
    
        # Bounding box
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - outer_size) < TOL, \
            f"X extent: expected {outer_size}, got {bb_f.xlen:.3f}"
        assert abs(bb_f.ylen - outer_size) < TOL, \
            f"Y extent: expected {outer_size}, got {bb_f.ylen:.3f}"
        assert abs(bb_f.zlen - extrude_h) < TOL, \
            f"Z extent: expected {extrude_h}, got {bb_f.zlen:.3f}"
    
        # Volume must be reduced after cut
        assert result.val().Volume() < vol, \
            f"Volume after cut ({result.val().Volume():.1f}) should be less than outer solid ({vol:.1f})"
        assert result.val().Volume() > 0, \
            f"Volume must be positive, got {result.val().Volume():.1f}"
    
        # Approximate volume check
        # Outer vol ≈ outer_size^2*h - corner_corrections; use actual vol from step 1
        # Inner cut vol ≈ inner_size^2*cut_depth - corner_corrections; use actual vol_c
        expected_vol = vol - vol_c
        print(f"[Final] Expected volume (outer - cutter): {expected_vol:.2f}, actual: {result.val().Volume():.2f}")
        assert abs(result.val().Volume() - expected_vol) / expected_vol < 0.02, \
            f"Volume mismatch: expected ~{expected_vol:.1f}, got {result.val().Volume():.1f}"
    
        # Hollow cavity
        assert not solid_shape.isInside(cavity_point), \
            f"Cavity center {cavity_point} should be outside solid (hollow), but isInside=True"
    
        # Wall material
        assert solid_shape.isInside(wall_point), \
            f"Wall point {wall_point} should be inside solid, but isInside=False"
    
        # Base floor (5mm base remains)
        assert solid_shape.isInside(base_point), \
            f"Base floor point {base_point} should be inside solid, but isInside=False"
    
        # Face count > 6
        assert result.faces().size() > 6, \
            f"Face count should be > 6 for a rounded hollow mold, got {result.faces().size()}"
    
        # Cylindrical faces: outer 4 + inner 4 = at least 8
        assert result.faces("%Cylinder").size() >= 8, \
            f"Expected >= 8 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        print("\n[Final verification] All assertions PASSED ✓")
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997753/gpt_generated.stl')
