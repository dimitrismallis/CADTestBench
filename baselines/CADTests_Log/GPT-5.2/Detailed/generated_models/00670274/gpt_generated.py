import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given in prompt)
        L = 0.333015   # length in X
        W = 0.908225   # width in Y
        H = 0.006055   # height in Z
    
        cut = 0.090822  # square cutout size (X and Y)
    
        # -------------------------
        # Step 1: Base rectangular prism
        # -------------------------
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = L * W * H
        print("[Step 1 - Base] BoundingBox (x,y,z): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} (expected {L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Base] Volume: {vol1:.12f} (expected {expected_vol1:.12f})")
        print(f"[Step 1 - Base] Faces: {result.faces().size()} (expected 6)")
        ok_dims1 = (abs(bb1.xlen - L) < 1e-6 and abs(bb1.ylen - W) < 1e-6 and abs(bb1.zlen - H) < 1e-6)
        ok_vol1 = abs(vol1 - expected_vol1) / expected_vol1 < 1e-6
        print(f"[Step 1 - Base] {'PASS' if (ok_dims1 and ok_vol1 and result.faces().size()==6) else 'MISMATCH: base geometry incorrect'}")
    
        # -------------------------
        # Step 2: Four corner square cutouts (through full height)
        # -------------------------
        # Corner cutout centers are inset from outer corners by cut/2 in both X and Y
        x_off = L / 2 - cut / 2
        y_off = W / 2 - cut / 2
        cut_centers = [(sx * x_off, sy * y_off) for sx in (-1, 1) for sy in (-1, 1)]
    
        # Use cutThruAll for robustness (part thickness is only H)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(cut_centers)
            .rect(cut, cut, forConstruction=False)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_cut_vol = 4 * (cut * cut * H)
        expected_vol2 = expected_vol1 - expected_cut_vol
        print("[Step 2 - Corner cutouts] BoundingBox (x,y,z): "
              f"{bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f} (expected unchanged {L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 2 - Corner cutouts] Volume: {vol2:.12f} (expected {expected_vol2:.12f})")
        print(f"[Step 2 - Corner cutouts] Faces: {result.faces().size()} (informational)")
    
        plane_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Corner cutouts] Planar faces: {plane_faces} (expected > 6)")
        ok_dims2 = (abs(bb2.xlen - L) < 1e-6 and abs(bb2.ylen - W) < 1e-6 and abs(bb2.zlen - H) < 1e-6)
        ok_vol2 = abs(vol2 - expected_vol2) / expected_vol2 < 1e-6
        print(f"[Step 2 - Corner cutouts] {'PASS' if (ok_dims2 and ok_vol2 and plane_faces > 6) else 'MISMATCH: cutouts incorrect'}")
    
        # -------------------------
        # Final object verification
        # -------------------------
        final_solid = result.val()
        bb = final_solid.BoundingBox()
        vol = final_solid.Volume()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < 1e-6, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 1e-6, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < 1e-6, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check (base minus 4 square prisms)
        expected_vol = (L * W * H) - 4 * (cut * cut * H)
        assert expected_vol > 0, f"Expected volume should be positive, got {expected_vol}"
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        # Corner voids: points at the extreme corners near mid-thickness should be outside
        eps = 1e-4
        z_probe = 0.0  # mid-plane (since box is centered, z=0 is inside thickness)
        corner_probe_points = [
            ( L/2 - eps,  W/2 - eps, z_probe),
            ( L/2 - eps, -W/2 + eps, z_probe),
            (-L/2 + eps,  W/2 - eps, z_probe),
            (-L/2 + eps, -W/2 + eps, z_probe),
        ]
        for i, p in enumerate(corner_probe_points):
            inside = final_solid.isInside(p, tolerance=1e-9)
            assert inside is False, f"Corner cutout #{i}: expected point {p} to be outside (in cutout), but isInside returned {inside}"
    
        # Center point should remain inside
        assert final_solid.isInside((0, 0, 0), tolerance=1e-9) is True, "Center point expected inside solid"
    
        # Planar face count should increase beyond 6 due to cutouts
        assert result.faces("%Plane").size() > 6, f"Planar faces: expected > 6 after cutouts, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670274/gpt_generated.stl')
