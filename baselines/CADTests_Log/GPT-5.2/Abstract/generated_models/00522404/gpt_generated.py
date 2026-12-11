import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        square_len = 40.0          # square side length (X and Y in XY plane)
        base_thickness = 6.0       # small extrusion for base (along +Z)
    
        pillar_len_x = square_len
        pillar_len_y = square_len * 0.5   # about half the width
        pillar_height = 160.0             # very large extrusion (along +Z)
    
        # --- Step 1: Base square on XY plane, extruded by a small amount along +Z ---
        base = cq.Workplane("XY").rect(square_len, square_len).extrude(base_thickness)
    
        # --- Debug: Step 1 ---
        base_solid = base.val()
        bb1 = base_solid.BoundingBox()
        expected_vol1 = square_len * square_len * base_thickness
        print("[Step 1 - Base] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) "
              f"expected ~({square_len:.3f}, {square_len:.3f}, {base_thickness:.3f})")
        print(f"[Step 1 - Base] Volume: {base_solid.Volume():.3f} expected ~{expected_vol1:.3f}")
        print(f"[Step 1 - Base] Faces: {base.faces().size()} expected 6")
        print("[Step 1 - Base] " +
              ("PASS" if (abs(bb1.xlen - square_len) < 0.01 and
                          abs(bb1.ylen - square_len) < 0.01 and
                          abs(bb1.zlen - base_thickness) < 0.01) else
               "MISMATCH: base dimensions not as expected"))
    
        # --- Step 2: Pillar rectangle centered on base top, extruded by a very large amount along +Z ---
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(pillar_len_x, pillar_len_y)
            .extrude(pillar_height)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        expected_z = base_thickness + pillar_height
        expected_vol2 = expected_vol1 + (pillar_len_x * pillar_len_y * pillar_height)
        print("[Step 2 - Pillar] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) "
              f"expected ~({square_len:.3f}, {square_len:.3f}, {expected_z:.3f})")
        print(f"[Step 2 - Pillar] Volume: {solid2.Volume():.3f} expected ~{expected_vol2:.3f}")
        print(f"[Step 2 - Pillar] Solids: {result.solids().size()} expected 1")
        print(f"[Step 2 - Pillar] Faces: {result.faces().size()} (informational)")
        print("[Step 2 - Pillar] " +
              ("PASS" if (abs(bb2.xlen - square_len) < 0.01 and
                          abs(bb2.ylen - square_len) < 0.01 and
                          abs(bb2.zlen - expected_z) < 0.01) else
               "MISMATCH: overall dimensions not as expected"))
    
        # --- Final object verification ---
        final_solid = result.val()
        bbF = final_solid.BoundingBox()
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Overall extents: base defines X/Y extents; pillar defines total Z height
        assert abs(bbF.xlen - square_len) < 0.01, f"X length: expected {square_len}, got {bbF.xlen}"
        assert abs(bbF.ylen - square_len) < 0.01, f"Y length: expected {square_len}, got {bbF.ylen}"
        assert abs(bbF.zlen - (base_thickness + pillar_height)) < 0.01, (
            f"Z length: expected {base_thickness + pillar_height}, got {bbF.zlen}"
        )
    
        # Volume check
        vol = final_solid.Volume()
        assert abs(vol - expected_vol2) / expected_vol2 < 1e-4, (
            f"Volume: expected {expected_vol2}, got {vol}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00522404/gpt_generated.stl')
