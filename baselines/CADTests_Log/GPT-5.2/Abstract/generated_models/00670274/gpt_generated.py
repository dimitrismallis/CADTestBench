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
        # Parameters
        L = 80.0          # overall length in X
        W = 50.0          # overall width in Y
        T = 10.0          # thickness in Z
        cut = 8.0         # square cutout size (side length)
        TOL = 1e-3
    
        # --- Step 1: Create base rectangle sketch and extrude to a solid plate ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = L * W * T
        print("[Step 1 - Base plate] BoundingBox (x,y,z): "
              f"{bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} (expected {L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base plate] Volume: {vol1:.2f} (expected {exp_vol1:.2f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected 6)")
        print("[Step 1 - Base plate] " +
              ("PASS" if (abs(bb1.xlen - L) < 0.01 and abs(bb1.ylen - W) < 0.01 and abs(bb1.zlen - T) < 0.01
                         and abs(vol1 - exp_vol1) / exp_vol1 < 1e-6)
               else "MISMATCH: base dimensions/volume unexpected"))
    
        # --- Step 2: Cut four small square cutouts at each corner (through all) ---
        # Corner square centers are offset inward from the outer corners by cut/2.
        dx = (L / 2.0) - (cut / 2.0)
        dy = (W / 2.0) - (cut / 2.0)
        corner_pts = [(-dx, -dy), (-dx, dy), (dx, -dy), (dx, dy)]
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(corner_pts)
            .rect(cut, cut)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        exp_vol2 = exp_vol1 - 4.0 * (cut * cut * T)
        print("[Step 2 - Corner cutouts] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} (expected unchanged {L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Corner cutouts] Volume: {vol2:.2f} (expected {exp_vol2:.2f})")
        print(f"[Step 2 - Corner cutouts] Total faces: {result.faces().size()} (expected > 6)")
        print(f"[Step 2 - Corner cutouts] Planar faces: {result.faces('%Plane').size()} (expected > 6)")
        print("[Step 2 - Corner cutouts] " +
              ("PASS" if (abs(bb2.xlen - L) < 0.01 and abs(bb2.ylen - W) < 0.01 and abs(bb2.zlen - T) < 0.01
                         and abs(vol2 - exp_vol2) / exp_vol2 < 0.02
                         and result.faces().size() > 6)
               else "MISMATCH: cutouts may be wrong (dims/volume/faces)"))
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - L) < 0.01, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 0.01, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < 0.01, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Volume check (base minus 4 through cutouts)
        expected_vol = exp_vol1 - 4.0 * (cut * cut * T)
        actual_vol = final.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Ensure the cutouts actually open the corners: points at extreme corners should now be outside.
        # (Use small offsets to avoid tolerance ambiguity right on edges.)
        eps = 0.2
        corner_test_points = [
            ( L/2 - eps,  W/2 - eps, T/2),
            ( L/2 - eps, -W/2 + eps, T/2),
            (-L/2 + eps,  W/2 - eps, T/2),
            (-L/2 + eps, -W/2 + eps, T/2),
        ]
        for i, p in enumerate(corner_test_points):
            inside = final.isInside(p, tolerance=1e-6)
            assert inside is False, f"Corner point {i} {p} should be in a cutout (outside solid), but isInside() returned {inside}"
    
        # Ensure a central point remains inside solid
        assert final.isInside((0, 0, 0), tolerance=1e-6) is True, "Center point should be inside the solid"
    
        # Face sanity: should have more than 6 faces after adding 4 corner cutouts
        face_count = result.faces().size()
        assert face_count > 6, f"Face count: expected > 6 after cutouts, got {face_count}"
    
        # All faces should be planar (this model has only planar faces)
        non_planar = result.faces("not(%Plane)").size()
        assert non_planar == 0, f"Non-planar faces: expected 0, got {non_planar}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670274/gpt_generated.stl')
