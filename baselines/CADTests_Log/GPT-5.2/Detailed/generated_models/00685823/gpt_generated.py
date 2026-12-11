import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided)
        L = 0.668421   # length (X)
        W = 0.334211   # width  (Y)
        H = 0.668421   # height (Z)
    
        cut_d = 0.7 * 0.375  # 0.2625
        r = cut_d / 2.0      # 0.13125
    
        TOL = 1e-4
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        expected_vol1 = L * W * H
        print(f"[Step 1 - Base block] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Base block] Expected: x={L:.6f}, y={W:.6f}, z={H:.6f}")
        print(f"[Step 1 - Base block] Volume: {vol1:.9f}, Expected: {expected_vol1:.9f}")
        print(f"[Step 1 - Base block] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base block] {'PASS' if (abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-H)<TOL) else 'MISMATCH: base block dims'}")
    
        # --- Step 2: Quarter-circle cutout at top-right corner (cut thru all) ---
        # Workplane on top face; move to the top-right corner of the *rectangle* (L/2, W/2)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(L/2.0, W/2.0)
            .circle(r)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_area2 = (L * W) - (math.pi * r * r / 4.0)
        expected_vol2 = expected_area2 * H
        cyl_faces2 = result.faces("%Cylinder").size()
        print(f"[Step 2 - Corner quadrant cut] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Corner quadrant cut] Expected bbox unchanged: x={L:.6f}, y={W:.6f}, z={H:.6f}")
        print(f"[Step 2 - Corner quadrant cut] Volume: {vol2:.9f}, Expected: {expected_vol2:.9f}")
        print(f"[Step 2 - Corner quadrant cut] Cylindrical faces: {cyl_faces2} (expected >=1)")
        print(f"[Step 2 - Corner quadrant cut] {'PASS' if (abs(bb2.xlen-L)<TOL and abs(bb2.ylen-W)<TOL and abs(bb2.zlen-H)<TOL and cyl_faces2>=1) else 'MISMATCH: cutout or dims'}")
    
        # --- Step 3: (No-op) Final state reporting ---
        # (Kept as a separate step for consistent staged debug.)
        bb3 = result.val().BoundingBox()
        faces3 = result.faces().size()
        print(f"[Step 3 - Final] Faces: {faces3}")
        print(f"[Step 3 - Final] Solids: {result.solids().size()}")
        print(f"[Step 3 - Final] {'PASS' if result.solids().size()==1 else 'MISMATCH: not a single solid'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Extents should remain those of the original block (cut is internal at corner)
        assert abs(bb.xmax - (L/2.0)) < TOL, f"xmax: expected {L/2.0}, got {bb.xmax}"
        assert abs(bb.ymax - (W/2.0)) < TOL, f"ymax: expected {W/2.0}, got {bb.ymax}"
        assert abs(bb.xmin - (-L/2.0)) < TOL, f"xmin: expected {-L/2.0}, got {bb.xmin}"
        assert abs(bb.ymin - (-W/2.0)) < TOL, f"ymin: expected {-W/2.0}, got {bb.ymin}"
    
        expected_area = (L * W) - (math.pi * r * r / 4.0)
        expected_vol = expected_area * H
        actual_vol = result.val().Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err:.6f})"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1 (quarter-cylinder cut), got {cyl_faces}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00685823/gpt_generated.stl')
