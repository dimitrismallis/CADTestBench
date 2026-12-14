import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        side = 60.0
        thickness = 10.0
        semi_diam = (2.0 / 3.0) * side
        r = semi_diam / 2.0
    
        h = (math.sqrt(3) / 2.0) * side  # equilateral triangle height
    
        # Downward pointing triangle vertices in XY
        v_bottom = (0.0, -2.0 * h / 3.0)
        v_left = (-side / 2.0, h / 3.0)
        v_right = (side / 2.0, h / 3.0)
        yb = v_bottom[1]
    
        # --- Step 1: Build triangular prism ---
        base = (
            cq.Workplane("XY")
            .moveTo(*v_bottom)
            .lineTo(*v_left)
            .lineTo(*v_right)
            .close()
            .extrude(thickness)
        )
    
        # --- Debug: Step 1 ---
        solid1 = base.val()
        bb1 = solid1.BoundingBox()
        tri_area = (math.sqrt(3) / 4.0) * side * side
        expected_vol1 = tri_area * thickness
        print("[Step 1 - Triangular prism] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) expected ({side:.3f}, {h:.3f}, {thickness:.3f})")
        print(f"[Step 1 - Triangular prism] Volume: {solid1.Volume():.6f} expected ~{expected_vol1:.6f}")
        print(f"[Step 1 - Triangular prism] Faces: {base.faces().size()} (expected: 5)")
        pass1 = (abs(bb1.xlen - side) < 1e-2) and (abs(bb1.ylen - h) < 1e-2) and (abs(bb1.zlen - thickness) < 1e-2)
        print(f"[Step 1 - Triangular prism] {'PASS' if pass1 else 'MISMATCH: base prism dimensions wrong'}")
    
        # --- Step 2: Create semicircle cutter solid by extruding semicircle profile on XY ---
        # Semicircle centered at (0, yb), diameter endpoints (-r,yb) to (r,yb), bulge downward.
        cutter = (
            cq.Workplane("XY")
            .moveTo(-r, yb)
            .threePointArc((0.0, yb - r), (r, yb))
            .lineTo(-r, yb)
            .close()
            .extrude(thickness)  # spans z=0..thickness, matching base
        )
    
        # --- Debug: Step 2 ---
        bb2 = cutter.val().BoundingBox()
        expected_cutter_vol = 0.5 * math.pi * (r ** 2) * thickness
        print("[Step 2 - Semicircle cutter] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) expected (~{2*r:.3f}, ~{r:.3f}, {thickness:.3f})")
        print(f"[Step 2 - Semicircle cutter] Volume: {cutter.val().Volume():.6f} expected ~{expected_cutter_vol:.6f}")
        print(f"[Step 2 - Semicircle cutter] Faces: {cutter.faces().size()} (expected: 5 for an extruded semicircle)")
        pass2 = (abs(bb2.xlen - 2*r) < 1e-2) and (abs(bb2.ylen - r) < 1e-2) and (abs(bb2.zlen - thickness) < 1e-2)
        print(f"[Step 2 - Semicircle cutter] {'PASS' if pass2 else 'MISMATCH: cutter size wrong'}")
    
        # --- Step 3: Boolean cut ---
        result = base.cut(cutter)
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        print("[Step 3 - Cut result] BoundingBox (xlen,ylen,zlen): "
              f"({bb3.xlen:.3f}, {bb3.ylen:.3f}, {bb3.zlen:.3f}) expected ({side:.3f}, {h:.3f}, {thickness:.3f})")
        print(f"[Step 3 - Cut result] Volume: {solid3.Volume():.6f} (should be < {expected_vol1:.6f})")
        print(f"[Step 3 - Cut result] Faces: {result.faces().size()} (expected: > 5 after cut)")
        cyl_faces3 = result.faces("%CYLINDER").size()
        print(f"[Step 3 - Cut result] Cylindrical faces: {cyl_faces3} (expected: 1)")
        pass3 = (solid3.Volume() < solid1.Volume() * 0.999) and (cyl_faces3 >= 1)
        print(f"[Step 3 - Cut result] {'PASS' if pass3 else 'MISMATCH: cut did not remove material'}")
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - side) < TOL, f"X length: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - h) < TOL, f"Y length: expected {h}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z length: expected {thickness}, got {bb.zlen}"
    
        # Orientation: lowest Y should be at triangle bottom tip (not affected by cut except locally above that point)
        assert abs(bb.ymin - yb) < TOL, f"Pointing-down check (ymin): expected ~{yb}, got {bb.ymin}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Ensure cut removed material: volume reduced by about semicircle prism volume (allow some tolerance due to overlap with triangle boundaries)
        actual_vol = solid.Volume()
        assert actual_vol < expected_vol1 - 0.2 * expected_cutter_vol, (
            f"Volume: expected noticeable reduction from {expected_vol1:.6f}, got {actual_vol:.6f}"
        )
    
        # Cylindrical face from extruded semicircle arc
        cyl = result.faces("%CYLINDER").size()
        assert cyl == 1, f"Cylindrical faces: expected 1, got {cyl}"
    
        # Parameter sanity
        assert abs(semi_diam - (2.0 / 3.0) * side) < 1e-9, (
            f"Semicircle diameter param mismatch: expected {(2.0/3.0)*side}, got {semi_diam}"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00998714/gpt_generated.stl')
