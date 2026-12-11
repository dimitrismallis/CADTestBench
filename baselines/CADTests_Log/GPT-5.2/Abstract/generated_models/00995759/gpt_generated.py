import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 80.0   # rectangle length (X)  -> longer side
        W = 40.0   # rectangle width  (Y)
        T = 12.0   # extrusion thickness (Z)
    
        R = 12.0   # semicircle radius; diameter = 24 <= W (40) so it fits on the top face
    
        TOL = 1e-2
    
        # --- Step 1: Sketch rectangle and extrude to make base block ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = L * W * T
        print("[Step 1 - Base block] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) | expected ({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base block] Volume: {s1.Volume():.2f} | expected {expected_vol1:.2f}")
        print(f"[Step 1 - Base block] Faces: {result.faces().size()} | expected 6")
        print(f"[Step 1 - Base block] "
              f"{'PASS' if (abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-T)<TOL) else 'MISMATCH: base dimensions'}")
    
        # --- Step 2: Sketch semicircle on top face, flat edge on longer side (X) at +Y edge ---
        # Semicircle profile in the top face workplane:
        # - Diameter lies along X axis from (-R, W/2) to (+R, W/2)
        # - Arc bulges inward (toward -Y) by making the arc go through (0, W/2 - R)
        wp_top = result.faces(">Z").workplane(centerOption="CenterOfMass")
        semi_profile = (
            wp_top
            .moveTo(-R, W/2)                         # left end of diameter on +Y edge
            .threePointArc((0, W/2 - R), (R, W/2))    # arc to right end, bulging inward
            .lineTo(-R, W/2)                         # close with the flat edge (diameter) on +Y edge
            .close()
        )
    
        # (No geometry change yet; still just pending wire on the workplane stack/context)
        # --- Debug: Step 2 ---
        s2 = semi_profile.findSolid()
        bb2 = s2.BoundingBox()
        print("[Step 2 - Semicircle sketch (pending)] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) | expected unchanged ({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Semicircle sketch (pending)] Volume: {s2.Volume():.2f} | expected unchanged {expected_vol1:.2f}")
        print(f"[Step 2 - Semicircle sketch (pending)] Faces: {semi_profile.faces().size()} | (still base solid faces, expected 6)")
        print(f"[Step 2 - Semicircle sketch (pending)] "
              f"{'PASS' if abs(bb2.xlen-L)<TOL and abs(bb2.ylen-W)<TOL and abs(bb2.zlen-T)<TOL else 'MISMATCH: bbox changed unexpectedly'}")
    
        # --- Step 3: Cut the semicircle downward through the block thickness (negative extrude) ---
        # Use cutThruAll to guarantee full cut regardless of thickness.
        result = semi_profile.cutThruAll()
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        base_vol = expected_vol1
        cut_vol = 0.5 * math.pi * (R ** 2) * T  # half-cylinder volume
        expected_vol3 = base_vol - cut_vol
    
        print("[Step 3 - Semicircle cutout] BoundingBox (xlen, ylen, zlen): "
              f"({bb3.xlen:.2f}, {bb3.ylen:.2f}, {bb3.zlen:.2f}) | expected unchanged ({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 3 - Semicircle cutout] Volume: {s3.Volume():.2f} | expected {expected_vol3:.2f}")
        print(f"[Step 3 - Semicircle cutout] Total faces: {result.faces().size()} | expected > 6 (due to cut surfaces)")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Semicircle cutout] Cylindrical faces: {cyl_faces} | expected 1 (curved wall of half-cylinder)")
        print(f"[Step 3 - Semicircle cutout] "
              f"{'PASS' if (abs(bb3.xlen-L)<TOL and abs(bb3.ylen-W)<TOL and abs(bb3.zlen-T)<TOL) else 'MISMATCH: bbox changed'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        vol = final.Volume()
        assert abs(vol - expected_vol3) / expected_vol3 < 0.02, (
            f"Volume: expected ~{expected_vol3:.3f} (base minus half-cylinder cut), got {vol:.3f}"
        )
    
        # The cut creates one cylindrical face (the curved wall). Some kernels may split faces,
        # so accept >=1 but require at least one.
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final >= 1, f"Cylindrical faces: expected >= 1 from semicircular cutout, got {cyl_faces_final}"
    
        # Ensure top face still exists and is planar
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces(">Z").faces("%Plane").size() == 1, "Top face should be planar"
    
        # Basic sanity: should still be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00995759/gpt_generated.stl')
