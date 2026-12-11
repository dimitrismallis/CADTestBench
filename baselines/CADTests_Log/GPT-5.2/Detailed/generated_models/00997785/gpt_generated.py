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
        # Parameters (units as provided)
        hex_side = 1.50001
        hex_height = 0.409382
    
        sq_side = 0.867904
        sq_rot_deg = 45.0
        sq_height = 0.272921
    
        TOL = 1e-4
    
        # Derived expected values
        # Regular hexagon: circumradius R = side length; across flats = sqrt(3)*s; across corners = 2*s
        hex_R = hex_side
        hex_across_corners = 2.0 * hex_side
        hex_across_flats = math.sqrt(3.0) * hex_side
        hex_area = (3.0 * math.sqrt(3.0) / 2.0) * (hex_side ** 2)
    
        # Rotated square: its axis-aligned bounding box side becomes s*sqrt(2)
        sq_bb_xy = sq_side * math.sqrt(2.0)
        sq_area = sq_side ** 2
    
        # --- Step 1: Base hexagon prism ---
        # Use polygon with diameter=2*R -> circumdiameter
        result = (
            cq.Workplane("XY")
            .polygon(6, 2.0 * hex_R)
            .extrude(hex_height)
        )
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        exp_vol1 = hex_area * hex_height
        print("[Step 1 - Hex prism] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f})")
        print("[Step 1 - Hex prism] Expected zlen:", f"{hex_height:.6f}")
        print("[Step 1 - Hex prism] Expected approx x/y extents within: "
              f"xlen~{hex_across_corners:.6f}, ylen~{hex_across_flats:.6f} (orientation-dependent)")
        print(f"[Step 1 - Hex prism] Volume: {vol1:.9f}, expected: {exp_vol1:.9f}")
        print(f"[Step 1 - Hex prism] Faces: {result.faces().size()} (expected: 8 for a hex prism)")
        print("[Step 1 - Hex prism] PASS"
              if (abs(bb1.zlen - hex_height) < 5e-6 and abs(vol1 - exp_vol1) / exp_vol1 < 1e-3)
              else "[Step 1 - Hex prism] MISMATCH: height/volume differ")
    
        # --- Step 2: Square tier on top, rotated 45 degrees ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(sq_side, sq_side)
            .rotate((0, 0, 0), (0, 0, 1), sq_rot_deg)
            .extrude(sq_height, combine=True)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        exp_vol2 = exp_vol1 + sq_area * sq_height
        print("[Step 2 - Add rotated square tier] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f})")
        print("[Step 2 - Add rotated square tier] Expected zlen:", f"{(hex_height + sq_height):.6f}")
        print("[Step 2 - Add rotated square tier] Square expected XY BB side (if isolated):", f"{sq_bb_xy:.6f}")
        print(f"[Step 2 - Add rotated square tier] Volume: {vol2:.9f}, expected: {exp_vol2:.9f}")
        print(f"[Step 2 - Add rotated square tier] Faces: {result.faces().size()} (should be > Step1 due to added tier)")
        print(f"[Step 2 - Add rotated square tier] Planar faces: {result.faces('%Plane').size()} (expected >= 2)")
        print("[Step 2 - Add rotated square tier] PASS"
              if (abs(bb2.zlen - (hex_height + sq_height)) < 5e-6 and abs(vol2 - exp_vol2) / exp_vol2 < 1e-3)
              else "[Step 2 - Add rotated square tier] MISMATCH: height/volume differ")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.zlen - (hex_height + sq_height)) < 1e-5, (
            f"Overall height zlen: expected {(hex_height + sq_height):.6f}, got {bb.zlen:.6f}"
        )
    
        # Ensure base dominates XY extents (square tier should not exceed hex prism in XY)
        assert bb.xlen <= hex_across_corners + 1e-3, (
            f"Overall xlen too large: expected <= {hex_across_corners + 1e-3:.6f}, got {bb.xlen:.6f}"
        )
        assert bb.ylen <= hex_across_corners + 1e-3, (
            f"Overall ylen too large: expected <= {hex_across_corners + 1e-3:.6f}, got {bb.ylen:.6f}"
        )
        # Also ensure extents are at least as big as hex across flats (in some axis)
        assert (bb.xlen >= hex_across_flats - 1e-3) or (bb.ylen >= hex_across_flats - 1e-3), (
            f"Overall XY seems too small for hex: xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, "
            f"expected at least one >= {hex_across_flats - 1e-3:.6f}"
        )
    
        # Volume check (hex prism + square prism; square sits on top so no overlap volume beyond touching face)
        expected_volume = exp_vol1 + sq_area * sq_height
        actual_volume = solid.Volume()
        assert abs(actual_volume - expected_volume) / expected_volume < 2e-3, (
            f"Volume: expected ~{expected_volume:.9f}, got {actual_volume:.9f}"
        )
    
        # Face sanity:
        # Hex prism alone has 8 faces; adding a square tier adds 4 vertical faces and one top face,
        # and splits the original top face into multiple planar faces.
        face_count = final.faces().size()
        assert face_count >= 12, f"Faces: expected >= 12 after tier addition, got {face_count}"
        assert final.faces("%Plane").size() >= 6, (
            f"Planar faces: expected >= 6 (bottom, multiple top/step faces), got {final.faces('%Plane').size()}"
        )
    
        # Centering / symmetry: center of mass should lie on Z axis (x≈0,y≈0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, (
            f"Center of mass not centered: expected x≈0,y≈0 got ({com.x:.9f},{com.y:.9f})"
        )
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997785/gpt_generated.stl')
