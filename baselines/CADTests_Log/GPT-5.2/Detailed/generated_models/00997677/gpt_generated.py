import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_info(wp: cq.Workplane):
        s = wp.val()
        bb = s.BoundingBox()
        return bb, s.Volume(), wp.faces().size(), wp.edges().size(), wp.vertices().size()
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given in prompt)
        L = 1.5
        W = 0.75
        t_base = 0.034954
    
        col_L = 0.35911
        col_W = 0.581568
        col_H = 0.699153
    
        margin = 0.055864  # margin from edge of base rectangle to column rectangle
    
        # Derived placements (symmetric along X)
        x0 = (L / 2.0) - margin - (col_L / 2.0)
        pts = [(-x0, 0.0), (x0, 0.0)]
    
        # --- Step 1: Base plate ---
        result = cq.Workplane("XY").rect(L, W).extrude(t_base)
    
        # --- Debug: Step 1 ---
        bb, vol, nF, nE, nV = _bb_info(result)
        expected_vol_1 = L * W * t_base
        print(f"[Step 1 - Base] BB (x,y,z)=({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) expected=({L:.6f}, {W:.6f}, {t_base:.6f})")
        print(f"[Step 1 - Base] Volume={vol:.9f} expected={expected_vol_1:.9f}")
        print(f"[Step 1 - Base] Faces={nF} (expected 6), Edges={nE}, Vertices={nV}")
        print(f"[Step 1 - Base] {'PASS' if (abs(bb.xlen-L)<1e-6 and abs(bb.ylen-W)<1e-6 and abs(bb.zlen-t_base)<1e-6) else 'MISMATCH: base dimensions'}")
    
        # --- Step 2: Two columns from top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .rect(col_L, col_W)
            .extrude(col_H)
        )
    
        # --- Debug: Step 2 ---
        bb, vol, nF, nE, nV = _bb_info(result)
        expected_vol_2 = (L * W * t_base) + 2.0 * (col_L * col_W * col_H)
        expected_z_2 = t_base + col_H
        print(f"[Step 2 - Columns] BB (x,y,z)=({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) expected zlen≈{expected_z_2:.6f}")
        print(f"[Step 2 - Columns] Volume={vol:.9f} expected≈{expected_vol_2:.9f}")
        print(f"[Step 2 - Columns] Faces={nF}, CylFaces={result.faces('%Cylinder').size()} (expected 0)")
        ok_z = abs(bb.zlen - expected_z_2) < 1e-6
        ok_vol = abs(vol - expected_vol_2) / expected_vol_2 < 1e-6
        print(f"[Step 2 - Columns] {'PASS' if (ok_z and ok_vol) else 'MISMATCH: height/volume after column extrude'}")
    
        # --- Step 3: Translate assembly down by base thickness ---
        result = result.translate((0, 0, -t_base))
    
        # --- Debug: Step 3 ---
        bb, vol, nF, nE, nV = _bb_info(result)
        print(f"[Step 3 - Translate] BB zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f} expected zmin={-t_base:.6f}, zmax={col_H:.6f}")
        print(f"[Step 3 - Translate] Volume={vol:.9f} (should be unchanged from Step 2)")
        print(f"[Step 3 - Translate] Faces={nF}, Edges={nE}, Vertices={nV}")
        print(f"[Step 3 - Translate] {'PASS' if (abs(bb.zmin + t_base) < 1e-6 and abs(bb.zmax - col_H) < 1e-6) else 'MISMATCH: translation Z extents'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (t_base + col_H)) < TOL, f"Overall Z height: expected {t_base+col_H}, got {bb.zlen}"
    
        # Volume (base + 2 columns)
        expected_vol = (L * W * t_base) + 2.0 * (col_L * col_W * col_H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Only planar faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Column placement margin in X: outer edge at ±(L/2 - margin)
        x_outer = (L / 2.0) - margin
        x_inner = x_outer - col_L
        eps = 1e-4
    
        # Choose Z in middle of columns (columns in final are from z=0 to z=col_H)
        z_col_mid = col_H * 0.5
        assert 0.0 < z_col_mid < col_H, f"z_col_mid should be within (0, {col_H}), got {z_col_mid}"
    
        # Right column: just inside/outside edges
        assert solid.isInside((x_outer - eps, 0, z_col_mid), tolerance=1e-7), f"Inside right column near outer edge expected True at x={x_outer-eps}"
        assert (not solid.isInside((x_outer + eps, 0, z_col_mid), tolerance=1e-7)), f"Outside right column beyond outer edge expected False at x={x_outer+eps}"
        assert solid.isInside((x_inner + eps, 0, z_col_mid), tolerance=1e-7), f"Inside right column near inner edge expected True at x={x_inner+eps}"
        assert (not solid.isInside((x_inner - eps, 0, z_col_mid), tolerance=1e-7)), f"Outside right column beyond inner edge expected False at x={x_inner-eps}"
    
        # Left column symmetry
        assert solid.isInside((-x_outer + eps, 0, z_col_mid), tolerance=1e-7), f"Inside left column near outer edge expected True at x={-x_outer+eps}"
        assert (not solid.isInside((-x_outer - eps, 0, z_col_mid), tolerance=1e-7)), f"Outside left column beyond outer edge expected False at x={-x_outer-eps}"
    
        # Check base/column interface plane:
        # After translation: base spans z=[-t_base, 0], columns start at z=0.
        assert abs(bb.zmin - (-t_base)) < TOL, f"Bottom Z: expected {-t_base}, got {bb.zmin}"
        assert abs(bb.zmax - col_H) < TOL, f"Top Z: expected {col_H}, got {bb.zmax}"
    
        # At a point slightly above z=0, inside only at column footprints; at center should be outside.
        z_above_interface = 0.0 + eps
        assert (not solid.isInside((0, 0, z_above_interface), tolerance=1e-7)), "Above interface at center should be outside (no column there)"
        assert solid.isInside((x0, 0, z_above_interface), tolerance=1e-7), "Above interface at right column center should be inside"
    
        # At a point slightly below z=0, within base should be inside (even under column footprint)
        z_below_interface = 0.0 - eps
        assert solid.isInside((0, 0, z_below_interface), tolerance=1e-7), "Below interface within base should be inside at center"
        assert solid.isInside((x0, 0, z_below_interface), tolerance=1e-7), "Below interface within base should be inside under column footprint"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997677/gpt_generated.stl')
