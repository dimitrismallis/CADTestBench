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
        L = 160.0
        W = 30.0
        T = 6.0
        R = W / 2.0
        hole_d = 8.0
        hole_inset = 4.0
    
        rect_len = L - 2 * R
        assert rect_len > 0, "Invalid: L must be > W (since W=2R) to form a capsule."
    
        # -----------------------------
        # Step 1: Capsule outline (single wire) then extrude
        # -----------------------------
        xl = -rect_len / 2.0
        xr =  rect_len / 2.0
        yt =  R
        yb = -R
    
        base = (
            cq.Workplane("XY")
            .moveTo(xl, yt)
            .lineTo(xr, yt)
            .threePointArc((xr + R, 0.0), (xr, yb))   # right semicircle
            .lineTo(xl, yb)
            .threePointArc((xl - R, 0.0), (xl, yt))   # left semicircle
            .close()
            .extrude(T)
        )
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_area_xy = rect_len * W + math.pi * (R ** 2)
        expected_vol1 = expected_area_xy * T
        print(f"[Step 1 - Base capsule extrude] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Base capsule extrude] Expected BB: x={L:.2f}, y={W:.2f}, z={T:.2f}")
        print(f"[Step 1 - Base capsule extrude] Volume: {vol1:.2f}, Expected ~{expected_vol1:.2f}")
        print(f"[Step 1 - Base capsule extrude] Faces: {base.faces().size()} (expected: 6 typical)")
        pass1 = (abs(bb1.xlen - L) < 0.05 and abs(bb1.ylen - W) < 0.05 and abs(bb1.zlen - T) < 0.05)
        print(f"[Step 1 - Base capsule extrude] {'PASS' if pass1 else 'MISMATCH: overall dimensions wrong'}")
    
        # -----------------------------
        # Step 2: Two through holes near semicircle centers
        # -----------------------------
        x_end_center = (L / 2.0 - R)
        hole_pts = [(-(x_end_center - hole_inset), 0.0), (+(x_end_center - hole_inset), 0.0)]
    
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        expected_cyl_faces = 4  # typical face splitting: 2 cyl faces per through-hole
    
        hole_vol = 2 * (math.pi * (hole_d / 2.0) ** 2) * T
        expected_vol2 = expected_vol1 - hole_vol
        print(f"[Step 2 - Holes] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (should remain {L:.2f} x {W:.2f} x {T:.2f})")
        print(f"[Step 2 - Holes] Volume: {vol2:.2f}, Expected ~{expected_vol2:.2f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected: {expected_cyl_faces} for 2 through-holes)")
        pass2 = (abs(bb2.xlen - L) < 0.05 and abs(bb2.ylen - W) < 0.05 and abs(bb2.zlen - T) < 0.05 and cyl_faces == expected_cyl_faces)
        print(f"[Step 2 - Holes] {'PASS' if pass2 else 'MISMATCH: bbox changed or unexpected cylindrical-face count'}")
    
        # -----------------------------
        # Final object verification
        # -----------------------------
        TOL = 0.05
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall length (X) expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width (Y) expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall thickness (Z) expected {T}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Hole check via cylindrical faces (robust enough for this feature)
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final == expected_cyl_faces, (
            f"Cylindrical faces expected {expected_cyl_faces} (typical for 2 through-holes), got {cyl_faces_final}"
        )
    
        # Volume check
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol2) / expected_vol2
        assert rel_err < 0.02, f"Volume expected ~{expected_vol2:.2f}, got {actual_vol:.2f} (rel err {rel_err:.4f})"
    
        # Hole presence/position check using isInside:
        # - Point on hole axis at mid-thickness must be OUTSIDE the solid (because it's void).
        # - Nearby point shifted in +Y by (hole radius + margin) must be INSIDE (still within plate).
        z_mid = bb.zmin + T / 2.0
        hole_r = hole_d / 2.0
        margin = 1.0
        for (x, y) in hole_pts:
            on_axis = (x, y, z_mid)
            off_axis = (x, y + hole_r + margin, z_mid)
            assert solid.isInside(on_axis) is False, f"Expected hole void at {on_axis}, but point is inside solid"
            assert solid.isInside(off_axis) is True, f"Expected material near hole at {off_axis}, but point is not inside solid"
    
        # Symmetry sanity
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 0.02, f"Center of mass X expected ~0 due to symmetry, got {com.x}"
        assert abs(com.y) < 0.02, f"Center of mass Y expected ~0 due to symmetry, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00032961/gpt_generated.stl')
