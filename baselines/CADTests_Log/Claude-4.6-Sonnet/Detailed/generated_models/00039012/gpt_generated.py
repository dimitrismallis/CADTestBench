import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        """
        Flanged hollow pipe:
        - Outer diameter: 0.825" (flange outer diameter)
        - Inner diameter (bore): 0.70248"
        - Total height: 0.75"
        - Flange at base: the bottom 0.01125" of the tube (same OD as pipe)
    
        Build:
        1. Extrude outer circle (d=0.825") for full height 0.75" → solid cylinder
        2. Cut inner bore (d=0.70248") through full height → hollow tube
        The flange is inherently the bottom ring of the tube.
        """
    
        # --- Parameters ---
        inner_d  = 0.70248   # bore diameter (inches)
        outer_d  = 0.825     # outer/flange diameter (inches)
        pipe_h   = 0.75      # total pipe height (inches)
        flange_h = 0.01125   # flange height (inches) — bottom section of tube
    
        inner_r = inner_d / 2.0   # 0.35124"
        outer_r = outer_d / 2.0   # 0.4125"
    
        # --- Step 1: Outer solid cylinder, base at z=0, top at z=pipe_h ---
        result = (
            cq.Workplane("XY")
            .circle(outer_r)
            .extrude(pipe_h)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol_outer_expected = math.pi * outer_r**2 * pipe_h
        vol_outer_actual   = result.val().Volume()
        print(f"[Step 1 - Outer cylinder]")
        print(f"  BoundingBox: xlen={bb.xlen:.5f}, ylen={bb.ylen:.5f}, zlen={bb.zlen:.5f}")
        print(f"  Expected:    xlen={outer_d:.5f}, ylen={outer_d:.5f}, zlen={pipe_h:.5f}")
        print(f"  zmin={bb.zmin:.5f} (expected 0), zmax={bb.zmax:.5f} (expected {pipe_h})")
        print(f"  Volume: {vol_outer_actual:.6f}, Expected: {vol_outer_expected:.6f}")
        print(f"  Faces: {result.faces().size()} (expected 3 for cylinder: top, bottom, side)")
        bb_x_ok = abs(bb.xlen - outer_d) < 0.001
        bb_z_ok = abs(bb.zmin) < 0.001 and abs(bb.zmax - pipe_h) < 0.001
        vol_ok  = abs(vol_outer_actual - vol_outer_expected) / vol_outer_expected < 0.01
        print(f"  {'PASS' if bb_x_ok and bb_z_ok and vol_ok else 'MISMATCH'}: dims={bb_x_ok}, z_range={bb_z_ok}, vol={vol_ok}")
    
        # --- Step 2: Cut inner bore (d=0.70248") through full height ---
        result = (
            result
            .faces(">Z").workplane()
            .circle(inner_r)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        wall_vol_expected = math.pi * (outer_r**2 - inner_r**2) * pipe_h
        wall_vol_actual   = result.val().Volume()
        n_cyl   = result.faces("%Cylinder").size()
        n_plane = result.faces("%Plane").size()
        print(f"\n[Step 2 - Inner bore cut]")
        print(f"  BoundingBox: xlen={bb.xlen:.5f}, ylen={bb.ylen:.5f}, zlen={bb.zlen:.5f}")
        print(f"  zmin={bb.zmin:.5f} (expected 0), zmax={bb.zmax:.5f} (expected {pipe_h})")
        print(f"  Volume: {wall_vol_actual:.6f}, Expected (hollow tube): {wall_vol_expected:.6f}")
        print(f"  Cylindrical faces: {n_cyl} (expected 2: inner bore + outer surface)")
        print(f"  Planar faces: {n_plane} (expected 2: top annulus + bottom annulus)")
        vol_ok2 = abs(wall_vol_actual - wall_vol_expected) / wall_vol_expected < 0.01
        cyl_ok  = n_cyl == 2
        pln_ok  = n_plane == 2
        print(f"  {'PASS' if vol_ok2 and cyl_ok and pln_ok else 'MISMATCH'}: vol={vol_ok2}, cyl={cyl_ok}, plane={pln_ok}")
    
        # --- Debug: Verify hollow (bore check) ---
        bore_center = (0.0, 0.0, pipe_h / 2.0)
        wall_mid    = ((inner_r + outer_r) / 2.0, 0.0, pipe_h / 2.0)
        outside_pt  = (outer_r + 0.1, 0.0, pipe_h / 2.0)
        bore_inside  = result.val().isInside(bore_center)
        wall_inside  = result.val().isInside(wall_mid)
        out_inside   = result.val().isInside(outside_pt)
        print(f"\n[Step 2 - Hollow verification]")
        print(f"  Bore center {bore_center} isInside: {bore_inside} (expected False)")
        print(f"  Wall midpoint {wall_mid} isInside: {wall_inside} (expected True)")
        print(f"  Outside point {outside_pt} isInside: {out_inside} (expected False)")
        print(f"  {'PASS' if not bore_inside and wall_inside and not out_inside else 'MISMATCH'}")
    
        # --- Debug: Flange region check ---
        # The flange is the bottom 0.01125" of the tube
        # Check that the outer diameter at z=flange_h/2 is 0.825"
        flange_mid_z = flange_h / 2.0
        flange_outer_pt = (outer_r - 0.001, 0.0, flange_mid_z)
        flange_bore_pt  = (0.0, 0.0, flange_mid_z)
        flange_outer_inside = result.val().isInside(flange_outer_pt)
        flange_bore_inside  = result.val().isInside(flange_bore_pt)
        print(f"\n[Step 2 - Flange region check at z={flange_mid_z:.5f}]")
        print(f"  Near outer edge {flange_outer_pt} isInside: {flange_outer_inside} (expected True)")
        print(f"  Bore center {flange_bore_pt} isInside: {flange_bore_inside} (expected False)")
        print(f"  {'PASS' if flange_outer_inside and not flange_bore_inside else 'MISMATCH'}")
    
        # =========================================================
        # --- Final object verification ---
        # =========================================================
        TOL = 0.001
    
        # 1. Bounding box
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - outer_d) < TOL, \
            f"X extent: expected {outer_d:.5f}, got {bb_f.xlen:.5f}"
        assert abs(bb_f.ylen - outer_d) < TOL, \
            f"Y extent: expected {outer_d:.5f}, got {bb_f.ylen:.5f}"
        assert abs(bb_f.zlen - pipe_h) < TOL, \
            f"Z extent: expected {pipe_h:.5f}, got {bb_f.zlen:.5f}"
        assert abs(bb_f.zmin) < TOL, \
            f"Z base: expected 0, got {bb_f.zmin:.5f}"
        assert abs(bb_f.zmax - pipe_h) < TOL, \
            f"Z top: expected {pipe_h:.5f}, got {bb_f.zmax:.5f}"
    
        # 2. Volume of hollow tube
        expected_vol = math.pi * (outer_r**2 - inner_r**2) * pipe_h
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f} in³, got {actual_vol:.6f} in³"
    
        # 3. Face counts
        n_cyl_f   = result.faces("%Cylinder").size()
        n_plane_f = result.faces("%Plane").size()
        assert n_cyl_f == 2, \
            f"Cylindrical faces: expected 2 (inner bore + outer surface), got {n_cyl_f}"
        assert n_plane_f == 2, \
            f"Planar faces: expected 2 (top + bottom annuli), got {n_plane_f}"
    
        # 4. Hollow check: bore center must be outside solid
        assert not result.val().isInside((0.0, 0.0, pipe_h / 2.0)), \
            "Bore center should be outside solid (pipe is hollow)"
    
        # 5. Wall material check: midwall point must be inside solid
        assert result.val().isInside(((inner_r + outer_r) / 2.0, 0.0, pipe_h / 2.0)), \
            "Wall midpoint should be inside solid"
    
        # 6. Outside check: point beyond outer radius must be outside solid
        assert not result.val().isInside((outer_r + 0.1, 0.0, pipe_h / 2.0)), \
            "Point outside pipe should not be inside solid"
    
        # 7. Flange region: outer wall present at base
        assert result.val().isInside((outer_r - 0.001, 0.0, flange_h / 2.0)), \
            "Outer wall should be present in flange region"
    
        # 8. Flange bore: bore is open at base
        assert not result.val().isInside((0.0, 0.0, flange_h / 2.0)), \
            "Bore should be open (hollow) in flange region"
    
        # 9. Symmetry: center of mass should be at (0, 0, pipe_h/2)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0, got {com.x:.5f}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0, got {com.y:.5f}"
        assert abs(com.z - pipe_h / 2.0) < TOL, \
            f"CoM Z: expected {pipe_h/2.0:.5f}, got {com.z:.5f}"
    
        # 10. Outer diameter check via bounding box
        assert abs(bb_f.xlen - outer_d) < TOL, \
            f"Outer diameter (X): expected {outer_d}, got {bb_f.xlen}"
    
        # 11. Inner diameter check via facesIntersectedByLine
        # A line along X through the bore center should intersect 4 faces
        # (enter outer, enter inner bore, exit inner bore, exit outer)
        faces_hit = result.val().facesIntersectedByLine(
            (-outer_r - 0.1, 0.0, pipe_h / 2.0),
            (1.0, 0.0, 0.0)
        )
        assert len(faces_hit) == 4, \
            f"Faces intersected by horizontal line through bore: expected 4, got {len(faces_hit)}"
    
        print(f"\n{'='*50}")
        print(f"[Final] ALL ASSERTIONS PASSED ✓")
        print(f"[Final] Hollow pipe with flange:")
        print(f"  Outer diameter : {outer_d}\" ({outer_d*25.4:.3f} mm)")
        print(f"  Inner diameter : {inner_d}\" ({inner_d*25.4:.3f} mm)")
        print(f"  Wall thickness : {(outer_r - inner_r):.5f}\" ({(outer_r - inner_r)*25.4:.3f} mm)")
        print(f"  Total height   : {pipe_h}\" ({pipe_h*25.4:.3f} mm)")
        print(f"  Flange height  : {flange_h}\" ({flange_h*25.4:.3f} mm)")
        print(f"  Volume         : {actual_vol:.6f} in³")
        print(f"{'='*50}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00039012/gpt_generated.stl')
