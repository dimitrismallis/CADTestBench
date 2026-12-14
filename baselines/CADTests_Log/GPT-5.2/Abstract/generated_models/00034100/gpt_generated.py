import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -----------------------------
        # Parameters (mm)
        # -----------------------------
        L = 60.0          # rectangle length in X
        W = 30.0          # rectangle width in Y
        H = 12.0          # extrusion height in Z
    
        hole_d = 12.0
        hole_r = hole_d / 2.0
        hole_y = 6.0      # above midpoint along +Y
    
        slit_w = 1.0      # slit thickness in X
        tol = 1e-3
    
        # -----------------------------
        # Step 1: Rectangle extruded into a block
        # -----------------------------
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = L * W * H
        print("[Step 1 - Base block]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb1.xlen:.3f},{bb1.ylen:.3f},{bb1.zlen:.3f}) expected=({L:.3f},{W:.3f},{H:.3f})")
        print(f"  Volume={vol1:.3f} expected={exp_vol1:.3f}")
        print(f"  Faces total={result.faces().size()} expected~6")
        print("  " + ("PASS" if (abs(bb1.xlen-L)<tol and abs(bb1.ylen-W)<tol and abs(bb1.zlen-H)<tol) else "MISMATCH: base dimensions"))
        print("")
    
        # -----------------------------
        # Step 2: Circular through-hole (cut)
        # -----------------------------
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, hole_y)
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        hole_vol = math.pi * (hole_r ** 2) * H
        exp_vol2 = exp_vol1 - hole_vol
        cyl_faces2 = result.faces("%Cylinder").size()
        print("[Step 2 - Through-hole cut]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb2.xlen:.3f},{bb2.ylen:.3f},{bb2.zlen:.3f}) expected unchanged=({L:.3f},{W:.3f},{H:.3f})")
        print(f"  Volume={vol2:.3f} expected≈{exp_vol2:.3f} (base - cylindrical hole)")
        print(f"  Cylindrical faces count={cyl_faces2} expected≥1")
        print("  " + ("PASS" if (abs(bb2.xlen-L)<tol and abs(bb2.ylen-W)<tol and abs(bb2.zlen-H)<tol and cyl_faces2>=1) else "MISMATCH: hole or bbox"))
        print("")
    
        # -----------------------------
        # Step 3: Thin slit from top (+Y tangent) of hole to +Y short edge
        # -----------------------------
        y_start = hole_y + hole_r     # top tangent (+Y) of the hole in XY
        y_end = W / 2.0              # +Y edge of the rectangle
        raw_slit_len = y_end - y_start
        slit_len = max(0.0, raw_slit_len)
    
        if slit_len <= 0:
            slit_len = 0.1  # avoid degenerate sketch; will be flagged by debug
    
        slit_center_y = (y_start + y_end) / 2.0
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, slit_center_y)
            .rect(slit_w, slit_len)
            .cutThruAll()
        )
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        vol3 = s3.Volume()
    
        slit_removed_nominal = slit_w * slit_len * H
        exp_vol3_upper = exp_vol2 - 0.2 * slit_removed_nominal  # overlap reduces removal
        exp_vol3_lower = exp_vol2 - 1.0 * slit_removed_nominal
    
        cyl_faces3 = result.faces("%Cylinder").size()
        print("[Step 3 - Wire-cutter slit cut]")
        print(f"  Slit parameters: slit_w={slit_w:.3f}, slit_len={slit_len:.3f} (raw={raw_slit_len:.3f}), y_start={y_start:.3f}, y_end={y_end:.3f}")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb3.xlen:.3f},{bb3.ylen:.3f},{bb3.zlen:.3f}) expected unchanged=({L:.3f},{W:.3f},{H:.3f})")
        print(f"  Volume={vol3:.3f} expected between≈[{exp_vol3_lower:.3f}, {exp_vol3_upper:.3f}]")
        print(f"  Cylindrical faces count={cyl_faces3} expected≥1 (hole still present)")
        ok_vol_band = (vol3 <= exp_vol3_upper + 1e-6) and (vol3 >= exp_vol3_lower - 1e-6)
        print("  " + ("PASS" if (abs(bb3.xlen-L)<tol and abs(bb3.ylen-W)<tol and abs(bb3.zlen-H)<tol and ok_vol_band and cyl_faces3>=1) else "MISMATCH: slit or bbox/volume"))
        print("")
    
        # -----------------------------
        # --- Final object verification ---
        # -----------------------------
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - L) < 1e-2, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 1e-2, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < 1e-2, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Must be exactly one solid
        assert final.solids().size() == 1, f"Solid count: expected 1, got {final.solids().size()}"
    
        # Cylindrical face(s) from the hole
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1 (through-hole), got {cyl_faces}"
    
        # Volume bounds (slit overlap with hole makes exact calc tricky)
        base_vol = exp_vol1
        v_after_hole = exp_vol2
        nominal_slit = slit_w * max(0.0, (y_end - y_start)) * H
        assert vol < v_after_hole + 1e-6, (
            f"Volume: expected <= after-hole volume (slit removes more). After-hole≈{v_after_hole:.3f}, got {vol:.3f}"
        )
        assert vol > v_after_hole - 1.20 * (nominal_slit + 1e-6), (
            f"Volume: expected not to remove much more than nominal slit. "
            f"Lower bound≈{(v_after_hole - 1.20 * nominal_slit):.3f}, got {vol:.3f}"
        )
        assert vol < base_vol - 0.80 * hole_vol, (
            f"Volume: expected significant removal from hole. Base={base_vol:.3f}, hole_vol={hole_vol:.3f}, got {vol:.3f}"
        )
    
        # Slit should open to +Y edge:
        # Use points safely inside the slit void (avoid x=0 boundary ambiguity; avoid y extremely close to outer face)
        x_in_slit = slit_w * 0.25
        z_mid = H / 2.0
        y_near_edge_inside = (W / 2.0) - 0.5  # 0.5mm inboard from +Y face
    
        probe_slit_near_edge = (x_in_slit, y_near_edge_inside, z_mid)
        assert not solid.isInside(probe_slit_near_edge, tolerance=1e-6), (
            f"Slit opening check: point {probe_slit_near_edge} should be outside (in slit void), but isInside returned True"
        )
    
        # Also ensure material exists away from slit on the same Y:
        probe_material_near_edge = (slit_w * 4.0, y_near_edge_inside, z_mid)  # x=4mm from centerline
        assert solid.isInside(probe_material_near_edge, tolerance=1e-6), (
            f"Material check: point {probe_material_near_edge} should be inside solid (outside slit), but isInside returned False"
        )
    
        # Ensure slit exists between hole and edge (mid of slit span)
        y_mid_slit = (y_start + y_end) / 2.0
        probe_slit_mid = (x_in_slit, y_mid_slit, z_mid)
        assert not solid.isInside(probe_slit_mid, tolerance=1e-6), (
            f"Slit presence check: point {probe_slit_mid} should be outside (slit void), but isInside returned True"
        )
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00034100/gpt_generated.stl')
