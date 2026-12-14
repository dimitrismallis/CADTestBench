import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        hex_side = 1.50001
        hex_height = 0.409382
        sq_side = 0.867904
        sq_height = 0.272921
        hex_diameter = 2 * hex_side  # circumscribed circle diameter for polygon()
    
        # --- Step 1: Hexagon base extruded to hex_height ---
        hex_base = (
            cq.Workplane("XY")
            .polygon(6, hex_diameter)
            .extrude(hex_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = hex_base.val().BoundingBox()
        vol1 = hex_base.val().Volume()
        # Theoretical volume of regular hexagon: (3*sqrt(3)/2) * s^2 * h
        expected_vol1 = (3 * math.sqrt(3) / 2) * (hex_side ** 2) * hex_height
        face_count1 = hex_base.faces().size()
        print(f"[Step 1 - Hex Base] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Hex Base] Expected z (height): {hex_height:.6f}")
        print(f"[Step 1 - Hex Base] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Hex Base] Face count: {face_count1} (expected 8: top+bottom+6 sides)")
        print(f"[Step 1 - Hex Base] Z range: zmin={bb1.zmin:.6f}, zmax={bb1.zmax:.6f}")
        print(f"[Step 1 - Hex Base] {'PASS' if abs(bb1.zlen - hex_height) < 0.001 and abs(vol1 - expected_vol1) / expected_vol1 < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Square on top of hexagon, rotated 45°, extruded upward ---
        # We work on the top face of the hexagon (z = hex_height),
        # draw a square of side sq_side, rotate 45°, extrude sq_height upward.
        # Using .transformed(rotate=...) to apply 45° rotation around Z axis.
        result = (
            hex_base
            .faces(">Z")
            .workplane()
            .transformed(rotate=cq.Vector(0, 0, 45))
            .rect(sq_side, sq_side)
            .extrude(sq_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        sq_vol = sq_side * sq_side * sq_height
        expected_vol2 = expected_vol1 + sq_vol
        face_count2 = result.faces().size()
        total_height = hex_height + sq_height
        print(f"[Step 2 - Square Top] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Square Top] Expected total z (height): {total_height:.6f}")
        print(f"[Step 2 - Square Top] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Square Top] Face count: {face_count2}")
        print(f"[Step 2 - Square Top] Z range: zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f}")
        # The square rotated 45° has diagonal = sq_side * sqrt(2)
        sq_diagonal = sq_side * math.sqrt(2)
        print(f"[Step 2 - Square Top] Square diagonal (expected XY extent): {sq_diagonal:.6f}")
        print(f"[Step 2 - Square Top] {'PASS' if abs(bb2.zlen - total_height) < 0.001 else 'MISMATCH: height wrong'}")
        print(f"[Step 2 - Square Top] {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.02 else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Height check: total height = hex_height + sq_height
        total_h = hex_height + sq_height
        assert abs(bb.zlen - total_h) < TOL, \
            f"Total height: expected {total_h:.6f}, got {bb.zlen:.6f}"
    
        # Z range: centered extrusion means zmin = -hex_height/2... 
        # Actually polygon().extrude() starts from z=0 and goes up by default
        # Let's check zmin is near 0 and zmax is near total_h
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected ~0.0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - total_h) < TOL, \
            f"Z max: expected {total_h:.6f}, got {bb.zmax:.6f}"
    
        # Volume check: hex base + square prism
        hex_vol = (3 * math.sqrt(3) / 2) * (hex_side ** 2) * hex_height
        sq_vol_check = sq_side * sq_side * sq_height
        expected_total_vol = hex_vol + sq_vol_check
        assert abs(vol - expected_total_vol) / expected_total_vol < 0.02, \
            f"Volume: expected ~{expected_total_vol:.6f}, got {vol:.6f}"
    
        # The hexagon base XY extent: flat-to-flat = sqrt(3) * side_length
        hex_flat_to_flat = math.sqrt(3) * hex_side
        # The hex circumscribed diameter = 2 * side_length
        hex_circum_diam = 2 * hex_side
        assert abs(bb.xlen - hex_circum_diam) < TOL or abs(bb.xlen - hex_flat_to_flat) < TOL, \
            f"X extent: expected ~{hex_circum_diam:.6f} or ~{hex_flat_to_flat:.6f}, got {bb.xlen:.6f}"
    
        # Face count: hex base has 8 faces (top+bottom+6 sides).
        # After adding square prism on top: the square sits on the hex top face,
        # so we get: hex bottom (1) + hex sides (6) + square sides (4) + square top (1)
        # The hex top face is partially or fully covered by the square.
        # Depending on boolean union, face count varies. Let's just check it's > 8.
        fc = result.faces().size()
        assert fc > 8, f"Face count should be > 8 for tiered object, got {fc}"
    
        # Check the square top face is at the correct height
        top_face_z = result.faces(">Z").val().Center().z
        assert abs(top_face_z - total_h) < TOL, \
            f"Top face Z center: expected {total_h:.6f}, got {top_face_z:.6f}"
    
        # Check the bottom face is at z=0
        bot_face_z = result.faces("<Z").val().Center().z
        assert abs(bot_face_z - 0.0) < TOL, \
            f"Bottom face Z center: expected 0.0, got {bot_face_z:.6f}"
    
        print(f"\n[Final Verification] All assertions passed!")
        print(f"[Final Verification] Total height: {bb.zlen:.6f}")
        print(f"[Final Verification] Total volume: {vol:.6f}")
        print(f"[Final Verification] Face count: {fc}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997785/gpt_generated.stl')
