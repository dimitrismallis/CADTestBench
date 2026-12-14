import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        S = 40.0          # square side length
        H = 12.0          # extrusion height
        R = 12.0          # cutout radius (quarter-circle bite at the corner)
        TOL = 1e-2
    
        # --- Step 1: Create the square block by extruding a square sketch ---
        base = cq.Workplane("XY").rect(S, S).extrude(H)
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = S * S * H
        print(f"[Step 1 - Square block] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Square block] Expected BB: x={S:.2f}, y={S:.2f}, z={H:.2f}")
        print(f"[Step 1 - Square block] Volume: {vol1:.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Square block] Faces: {base.faces().size()} (expected: 6)")
        print(f"[Step 1 - Square block] PASS? "
              f"{'PASS' if abs(bb1.xlen-S)<TOL and abs(bb1.ylen-S)<TOL and abs(bb1.zlen-H)<TOL else 'MISMATCH'}")
    
        # --- Step 2: Cut a quarter-cylinder from the top-right corner through all ---
        # Define cut circle center at the top-right corner of the square (in XY), on the top face workplane
        cx, cy = (S / 2.0, S / 2.0)
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(cx, cy)
            .circle(R)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = (S * S * H) - (0.25 * math.pi * R * R * H)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Corner cutout] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Corner cutout] Expected BB unchanged: x={S:.2f}, y={S:.2f}, z={H:.2f}")
        print(f"[Step 2 - Corner cutout] Volume: {vol2:.2f}")
        print(f"[Step 2 - Corner cutout] Expected volume (minus quarter-cylinder): {expected_vol2:.2f}")
        print(f"[Step 2 - Corner cutout] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Corner cutout] PASS? "
              f"{'PASS' if abs(bb2.xlen-S)<TOL and abs(bb2.ylen-S)<TOL and abs(bb2.zlen-H)<TOL else 'MISMATCH'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Overall size unchanged from original block
        assert abs(bb.xlen - S) < TOL, f"Overall X length: expected {S}, got {bb.xlen}"
        assert abs(bb.ylen - S) < TOL, f"Overall Y length: expected {S}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z length: expected {H}, got {bb.zlen}"
    
        # Volume should match square prism minus quarter-cylinder (tolerance for boolean ops)
        rel_err = abs(vol - expected_vol2) / expected_vol2
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol2:.3f}, got {vol:.3f} (rel err {rel_err:.3%})"
    
        # Should have exactly one cylindrical face from the quarter-cylinder wall
        assert result.faces("%Cylinder").size() == 1, (
            f"Cylindrical faces: expected 1 (quarter-cylinder wall), got {result.faces('%Cylinder').size()}"
        )
    
        # Sanity: should still have top and bottom planar faces
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00685823/gpt_generated.stl')
