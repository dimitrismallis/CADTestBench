import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 60.0   # base length in X
        W = 40.0   # base width in Y
        H = 6.0    # base thickness in Z (slightly extrude)
    
        slot_L = L * 0.5   # about half size
        slot_W = W * 0.5
        slot_depth = 3.0   # smaller than H, creates a blind pocket/slot
    
        TOL = 1e-2
    
        # --- Step 1: Base rectangle sketch + extrude ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = L * W * H
        print(f"[Step 1 - Base extrude] BB (x,y,z)=({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) expected=({L:.2f}, {W:.2f}, {H:.2f})")
        print(f"[Step 1 - Base extrude] Volume={vol1:.2f} expected={expected_vol1:.2f}")
        print(f"[Step 1 - Base extrude] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base extrude] PASS={abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-H)<TOL and abs(vol1-expected_vol1)/expected_vol1<1e-6}")
    
        # --- Step 2: Centered smaller rectangle on top face + negative extrude (cut) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(slot_L, slot_W)
            .cutBlind(-slot_depth)  # negative direction from top face => cut downward into the solid
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_vol2 = expected_vol1 - (slot_L * slot_W * slot_depth)
        print(f"[Step 2 - Slot cut] BB (x,y,z)=({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected unchanged=({L:.2f}, {W:.2f}, {H:.2f})")
        print(f"[Step 2 - Slot cut] Volume={vol2:.2f} expected~={expected_vol2:.2f}")
        print(f"[Step 2 - Slot cut] Total faces={result.faces().size()} (should be > 6 due to pocket faces)")
        print(f"[Step 2 - Slot cut] Cylindrical faces={result.faces('%Cylinder').size()} expected=0")
        print(f"[Step 2 - Slot cut] PASS={abs(bb2.xlen-L)<TOL and abs(bb2.ylen-W)<TOL and abs(bb2.zlen-H)<TOL and abs(vol2-expected_vol2)/expected_vol2<5e-3}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
        vol = final_solid.Volume()
    
        # Overall dimensions unchanged by the pocket
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z thickness: expected {H}, got {bb.zlen}"
    
        # Sanity: must be one solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Slot should not create any cylindrical faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Slot depth smaller than H => bottom face at <Z should still be a single planar face
        bottom_faces = result.faces("<Z").size()
        assert bottom_faces == 1, f"Bottom faces (<Z): expected 1 (slot not thru), got {bottom_faces}"
        assert result.faces("<Z").val().Area() > 0, "Bottom face area: expected > 0"
    
        # Volume should match base minus pocket (within tolerance for kernel numeric differences)
        expected_vol = expected_vol1 - (slot_L * slot_W * slot_depth)
        rel_err = abs(vol - expected_vol) / expected_vol
        assert rel_err < 5e-3, f"Volume: expected ~{expected_vol:.3f}, got {vol:.3f} (rel_err={rel_err:.6f})"
    
        # Pocket should increase face count beyond 6
        total_faces = result.faces().size()
        assert total_faces >= 10, f"Face count: expected >= 10 due to pocket, got {total_faces}"
    
        # Center of mass should remain on X=0 and Y=0 due to symmetry
        com = cq.Shape.centerOfMass(final_solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected 0, got {com.y}"
        assert (H/2 - slot_depth/2) <= com.z <= (H/2), f"Center of mass Z: expected between {(H/2 - slot_depth/2)} and {H/2}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997580/gpt_generated.stl')
