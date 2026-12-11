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
        # Parameters (mm)
        h = 40.0
        r_outer = 20.0
        r_inner = 14.0
        sector_angle_deg = 90.0  # cut-out angle (missing portion)
        tol = 1e-3
    
        # --- Step 1: Create hollow cylinder (pipe) ---
        # Make as an annular extrude for clean topology: circle(outer) - circle(inner)
        pipe = (
            cq.Workplane("XY")
            .circle(r_outer)
            .circle(r_inner)  # second circle makes an annulus wire
            .extrude(h)
        )
    
        # --- Debug: Step 1 ---
        s1 = pipe.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = math.pi * (r_outer**2 - r_inner**2) * h
        print("[Step 1 - Hollow cylinder] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) ; expected approx "
              f"({2*r_outer:.3f}, {2*r_outer:.3f}, {h:.3f})")
        print(f"[Step 1 - Hollow cylinder] Volume: {vol1:.3f} ; expected: {expected_vol1:.3f}")
        print(f"[Step 1 - Hollow cylinder] Faces total: {pipe.faces().size()} (expect: 4 planar + 2 cylindrical = 6)")
        cyl_faces_1 = pipe.faces("%Cylinder").size()
        plane_faces_1 = pipe.faces("%Plane").size()
        print(f"[Step 1 - Hollow cylinder] Cylindrical faces: {cyl_faces_1} (expected: 2)")
        print(f"[Step 1 - Hollow cylinder] Planar faces: {plane_faces_1} (expected: 4)")
        pass1 = (abs(bb1.xlen - 2*r_outer) < 0.05 and abs(bb1.ylen - 2*r_outer) < 0.05 and abs(bb1.zlen - h) < 0.05)
        print(f"[Step 1 - Hollow cylinder] {'PASS' if pass1 else 'MISMATCH: overall dimensions not as expected'}")
    
        # --- Step 2: Cut out a sector (remove an angular wedge of the pipe) ---
        # Create a wedge (sector prism) that fully covers radial range and height, then cut.
        # Use the wedge primitive with angle/sector control.
        # Place wedge centered vertically on the pipe.
        r_cut = r_outer + 2.0  # extend beyond outer radius to ensure full cut
        wedge = (
            cq.Workplane("XY")
            .wedge(
                dx=2 * r_cut,            # big enough in X
                dy=2 * r_cut,            # big enough in Y
                dz=h,                    # same height
                xmin=0.0, zmin=0.0,      # wedge profile params
                xmax=r_cut, zmax=r_cut
            )
            .translate((0, 0, h/2.0))    # align wedge's center in Z with pipe (pipe spans z=0..h)
            .rotate((0, 0, h/2.0), (0, 0, h/2.0 + 1.0), 0)  # no-op, but keeps pattern explicit
        )
    
        # The built-in wedge is a right wedge; to make an angular sector cut, we instead use a revolved sector:
        # Build a 2D sector and extrude it as the cutting tool (more deterministic for sector angle).
        sector = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(r_cut, 0)
            .threePointArc(
                (r_cut * math.cos(math.radians(sector_angle_deg/2.0)),
                 r_cut * math.sin(math.radians(sector_angle_deg/2.0))),
                (r_cut * math.cos(math.radians(sector_angle_deg)),
                 r_cut * math.sin(math.radians(sector_angle_deg)))
            )
            .close()
            .extrude(h)
        )
        # Center the sector in Z to match pipe (pipe is from 0..h already; sector also 0..h)
        # Keep it as-is.
    
        open_pipe = pipe.cut(sector)
    
        # --- Debug: Step 2 ---
        s2 = open_pipe.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_remaining_fraction = (360.0 - sector_angle_deg) / 360.0
        expected_vol2 = expected_vol1 * expected_remaining_fraction
        print("[Step 2 - Sector cut] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) ; note: x/y may still be ~2*R depending on cut angle")
        print(f"[Step 2 - Sector cut] Volume: {vol2:.3f} ; expected approx: {expected_vol2:.3f} "
              f"(remaining fraction {expected_remaining_fraction:.3f})")
        print(f"[Step 2 - Sector cut] Faces total: {open_pipe.faces().size()}")
        cyl_faces_2 = open_pipe.faces('%Cylinder').size()
        plane_faces_2 = open_pipe.faces('%Plane').size()
        print(f"[Step 2 - Sector cut] Cylindrical faces: {cyl_faces_2} (should still include inner+outer cylinder faces, so >= 2)")
        print(f"[Step 2 - Sector cut] Planar faces: {plane_faces_2} (should be >= 4; cut adds 2 more radial planar faces)")
        pass2 = (vol2 < vol1 and cyl_faces_2 >= 2 and abs(bb2.zlen - h) < 0.05)
        print(f"[Step 2 - Sector cut] {'PASS' if pass2 else 'MISMATCH: cut may not have applied correctly'}")
    
        # --- Final object verification ---
        final = open_pipe
        solid = final.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall extents: Z must match height; X/Y must not exceed 2*r_outer (can be slightly less after cut)
        assert abs(bb.zlen - h) < 0.05, f"Height (Z): expected {h}, got {bb.zlen}"
        assert bb.xlen <= 2*r_outer + 0.1, f"X extent: expected <= {2*r_outer+0.1}, got {bb.xlen}"
        assert bb.ylen <= 2*r_outer + 0.1, f"Y extent: expected <= {2*r_outer+0.1}, got {bb.ylen}"
        assert bb.xlen > r_outer, f"X extent: expected still substantial (> {r_outer}), got {bb.xlen}"
        assert bb.ylen > r_outer, f"Y extent: expected still substantial (> {r_outer}), got {bb.ylen}"
    
        # Must still be hollow: check there are cylindrical faces for inner and outer surfaces
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected at least 2 (inner+outer), got {cyl_faces}"
    
        # Volume should match annulus * remaining fraction within tolerance (boolean ops can introduce small deviations)
        expected_vol = math.pi * (r_outer**2 - r_inner**2) * h * ((360.0 - sector_angle_deg) / 360.0)
        rel_err = abs(vol - expected_vol) / expected_vol
        assert rel_err < 0.05, f"Volume: expected ~{expected_vol:.3f}, got {vol:.3f} (rel err {rel_err:.3f})"
    
        # The cut should introduce at least two new planar faces (radial cut faces),
        # so planar face count should be >= the original 4.
        assert final.faces("%Plane").size() >= 4, (
            f"Planar faces: expected >= 4 after cut, got {final.faces('%Plane').size()}"
        )
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00995686/gpt_generated.stl')
