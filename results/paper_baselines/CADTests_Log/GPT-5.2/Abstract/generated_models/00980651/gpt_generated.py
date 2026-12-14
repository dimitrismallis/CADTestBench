import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        TOL = 1e-2
    
        # Hexagon defined by its circumradius (center to vertex)
        hex_circum_r = 20.0          # mm
        hex_height = 12.0            # mm
    
        # For a regular hexagon:
        # - across flats (distance between opposite sides) = sqrt(3) * R
        # - inscribed circle radius (apothem) = (sqrt(3)/2) * R
        hex_across_flats = math.sqrt(3) * hex_circum_r
        hex_apothem = (math.sqrt(3) / 2.0) * hex_circum_r
    
        # Cylinder slightly smaller than the hexagon (use inscribed circle minus clearance)
        clearance = 1.0              # mm radial clearance
        cyl_r = max(0.1, hex_apothem - clearance)
        cyl_height = hex_height / 2.0
    
        # --- Step 1: Create hexagon prism (regular hexagon extruded) ---
        # Use polygon(nSides, diameter) where diameter is the circumscribed circle diameter (2*R)
        result = (
            cq.Workplane("XY")
            .polygon(6, 2.0 * hex_circum_r)
            .extrude(hex_height)
        )
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_hex_area = (3.0 * math.sqrt(3) / 2.0) * (hex_circum_r ** 2)
        expected_vol1 = expected_hex_area * hex_height
        print("[Step 1 - Hex prism] BoundingBox (x,y,z): "
              f"{bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}")
        print(f"[Step 1 - Hex prism] Expected approx: x~{2*hex_circum_r:.3f}, "
              f"y~{hex_across_flats:.3f}, z={hex_height:.3f}")
        print(f"[Step 1 - Hex prism] Volume: {vol1:.3f}, expected ~{expected_vol1:.3f}")
        print(f"[Step 1 - Hex prism] Faces: {result.faces().size()} (expected: 8 for a hex prism)")
        print("[Step 1 - Hex prism] " +
              ("PASS" if abs(bb1.zlen - hex_height) < TOL else "MISMATCH: height not as expected"))
    
        # --- Step 2: Add top cylinder boss (smaller than hex), extrude to half hex height ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_r)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_vol2 = expected_vol1 + (math.pi * (cyl_r ** 2) * cyl_height)
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 2 - Add cylinder] BoundingBox (x,y,z): "
              f"{bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}")
        print(f"[Step 2 - Add cylinder] Expected overall z: {hex_height + cyl_height:.3f}")
        print(f"[Step 2 - Add cylinder] Volume: {vol2:.3f}, expected ~{expected_vol2:.3f}")
        print(f"[Step 2 - Add cylinder] Cylindrical faces: {cyl_faces} (expected: >=1)")
        print("[Step 2 - Add cylinder] " +
              ("PASS" if abs(bb2.zlen - (hex_height + cyl_height)) < TOL else "MISMATCH: total height not as expected"))
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall height must be hex_height + cyl_height
        assert abs(bb.zlen - (hex_height + cyl_height)) < TOL, (
            f"Overall Z height: expected {hex_height + cyl_height}, got {bb.zlen}"
        )
    
        # The base hex prism should dominate XY extents; X should be ~2R and Y ~sqrt(3)R (or swapped)
        # Because a polygon can be rotated, accept either orientation within tolerance.
        x_ok = abs(bb.xlen - (2.0 * hex_circum_r)) < 0.2
        y_ok = abs(bb.ylen - hex_across_flats) < 0.2
        x_ok_swapped = abs(bb.xlen - hex_across_flats) < 0.2
        y_ok_swapped = abs(bb.ylen - (2.0 * hex_circum_r)) < 0.2
        assert (x_ok and y_ok) or (x_ok_swapped and y_ok_swapped), (
            f"Overall XY extents unexpected. Got xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, "
            f"expected approx (2R={2*hex_circum_r:.3f}, AF={hex_across_flats:.3f}) in some order."
        )
    
        # Ensure a cylindrical face exists (the boss side wall)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 1, f"Expected at least 1 cylindrical face for the boss, got {cyl_face_count}"
    
        # Volume check (allow small relative error due to kernel tolerances)
        expected_total_vol = expected_vol1 + (math.pi * (cyl_r ** 2) * cyl_height)
        actual_vol = final.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 0.02, (
            f"Volume mismatch: expected ~{expected_total_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
        )
    
        # Center of mass should be on Z axis (symmetry)
        com = cq.Shape.centerOfMass(final)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, (
            f"Center of mass not on Z axis: expected x≈0,y≈0 got x={com.x}, y={com.y}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00980651/gpt_generated.stl')
