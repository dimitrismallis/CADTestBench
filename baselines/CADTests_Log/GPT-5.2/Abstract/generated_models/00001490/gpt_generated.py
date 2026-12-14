import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        outer_d = 100.0          # large diameter
        height = 30.0            # shorter than diameter
        hole_d = 20.0            # small central cutout
        TOL = 1e-2
    
        outer_r = outer_d / 2.0
        hole_r = hole_d / 2.0
    
        # --- Step 1: Create large (wide, short) cylinder ---
        result = cq.Workplane("XY").cylinder(height, outer_r)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print("[Step 1 - Outer cylinder] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) | Expected: ({outer_d:.2f}, {outer_d:.2f}, {height:.2f})")
        print(f"[Step 1 - Outer cylinder] Volume: {s1.Volume():.2f} | Expected: {math.pi * outer_r**2 * height:.2f}")
        print(f"[Step 1 - Outer cylinder] Faces total: {result.faces().size()} | Expected: 3 (top, bottom, curved)")
        cyl_faces_1 = result.faces("%Cylinder").size()
        print(f"[Step 1 - Outer cylinder] Cylindrical faces: {cyl_faces_1} | Expected: 1")
        pass_dims_1 = (abs(bb1.xlen - outer_d) < TOL and abs(bb1.ylen - outer_d) < TOL and abs(bb1.zlen - height) < TOL)
        print(f"[Step 1 - Outer cylinder] {'PASS' if pass_dims_1 else 'MISMATCH: outer cylinder dimensions'}")
    
        # --- Step 2: Cut central through-hole (small circular cutout through full height) ---
        # Using hole() from top face workplane produces a through-hole when depth is None on a solid.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol_2 = math.pi * outer_r**2 * height - math.pi * hole_r**2 * height
        print("[Step 2 - Through-hole] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) | Expected unchanged: ({outer_d:.2f}, {outer_d:.2f}, {height:.2f})")
        print(f"[Step 2 - Through-hole] Volume: {s2.Volume():.2f} | Expected: {expected_vol_2:.2f}")
        print(f"[Step 2 - Through-hole] Faces total: {result.faces().size()} | Expected: 4 (top annulus, bottom annulus, outer cyl, inner cyl)")
        cyl_faces_2 = result.faces("%Cylinder").size()
        print(f"[Step 2 - Through-hole] Cylindrical faces: {cyl_faces_2} | Expected: 2 (outer + hole wall)")
        # sanity check for hole existence: center point should be empty through the solid (at z=0 should be inside hole)
        inside_center = s2.isInside((0, 0, 0))
        print(f"[Step 2 - Through-hole] isInside((0,0,0)): {inside_center} | Expected: False (center removed)")
        pass_step2 = (abs(bb2.xlen - outer_d) < TOL and abs(bb2.zlen - height) < TOL and cyl_faces_2 == 2 and inside_center is False)
        print(f"[Step 2 - Through-hole] {'PASS' if pass_step2 else 'MISMATCH: hole / counts / bbox'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X size: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y size: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z size: expected {height}, got {bb.zlen}"
    
        # "Larger in diameter than height"
        assert outer_d > height, f"Design intent: expected diameter > height, got diameter={outer_d}, height={height}"
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Cylindrical faces: outer surface + inner hole wall
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Expected 2 cylindrical faces (outer + hole), got {cyl_faces}"
    
        # Center should be void, but material should exist away from center
        assert solid.isInside((0, 0, 0)) is False, "Expected center point (0,0,0) to be inside the through-hole (void), but it is inside solid"
        assert solid.isInside((outer_r * 0.75, 0, 0)) is True, "Expected point in the ring (at r=0.75*outer_r) to be inside solid, but it is not"
    
        # Volume check (analytical)
        expected_volume = math.pi * (outer_r**2 - hole_r**2) * height
        actual_volume = solid.Volume()
        rel_err = abs(actual_volume - expected_volume) / expected_volume
        assert rel_err < 0.01, f"Volume mismatch: expected {expected_volume}, got {actual_volume}, rel_err={rel_err:.4f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00001490/gpt_generated.stl')
