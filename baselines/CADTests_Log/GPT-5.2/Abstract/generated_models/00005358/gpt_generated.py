import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        outer_d = 30.0
        inner_d = 20.0
        thickness = 5.0
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        # --- Step 1: Outer cylinder (solid disk) ---
        result = cq.Workplane("XY").cylinder(thickness, outer_r)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * (outer_r**2) * thickness
        print("[Step 1 - Outer cylinder] BoundingBox (x,y,z): "
              f"{bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f} "
              f"(expected ~{outer_d:.3f}, {outer_d:.3f}, {thickness:.3f})")
        print(f"[Step 1 - Outer cylinder] Volume: {s1.Volume():.3f} (expected ~{expected_vol1:.3f})")
        print(f"[Step 1 - Outer cylinder] Faces: {result.faces().size()} (expected: 3 for a cylinder)")
        print(f"[Step 1 - Outer cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        ok1 = (abs(bb1.xlen - outer_d) < 0.05 and abs(bb1.ylen - outer_d) < 0.05 and abs(bb1.zlen - thickness) < 0.05)
        print(f"[Step 1 - Outer cylinder] {'PASS' if ok1 else 'MISMATCH: overall dimensions not as expected'}")
    
        # --- Step 2: Cut inner through-hole to form ring ---
        # Use top face workplane and hole() to cut through (default thru-all if depth=None for hole on a face)
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(inner_d)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = math.pi * (outer_r**2 - inner_r**2) * thickness
        print("[Step 2 - Inner hole cut] BoundingBox (x,y,z): "
              f"{bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f} "
              f"(expected ~{outer_d:.3f}, {outer_d:.3f}, {thickness:.3f})")
        print(f"[Step 2 - Inner hole cut] Volume: {s2.Volume():.3f} (expected ~{expected_vol2:.3f})")
        print(f"[Step 2 - Inner hole cut] Faces (total): {result.faces().size()} (expected: 4 for a ring: 2 planar + 2 cylindrical)")
        print(f"[Step 2 - Inner hole cut] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2)")
        print(f"[Step 2 - Inner hole cut] Planar faces: {result.faces('%Plane').size()} (expected: 2)")
        ok2 = (
            abs(bb2.xlen - outer_d) < 0.05 and abs(bb2.ylen - outer_d) < 0.05 and abs(bb2.zlen - thickness) < 0.05
            and result.faces("%Cylinder").size() == 2
        )
        print(f"[Step 2 - Inner hole cut] {'PASS' if ok2 else 'MISMATCH: ring dimensions/faces not as expected'}")
    
        # --- Final object verification ---
        TOL = 0.05
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - outer_d) < TOL, f"X size: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Y size: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z size: expected {thickness}, got {bb.zlen}"
    
        # Centering
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6, f"Center XY: expected (0,0), got ({c.x},{c.y})"
    
        # Faces: ring should have 2 planar (top/bottom) and 2 cylindrical (OD/ID)
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (OD+ID), got {cyl_faces}"
        assert plane_faces == 2, f"Planar faces: expected 2 (top+bottom), got {plane_faces}"
    
        # Volume
        expected_vol = math.pi * (outer_r**2 - inner_r**2) * thickness
        vol = solid.Volume()
        rel_err = abs(vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol}, got {vol} (rel err {rel_err:.4f})"
    
        # Simple inside/outside checks:
        # - point at center should be void (inside hole) -> not inside solid
        assert not solid.isInside((0, 0, 0)), "Center point should be in the hole (void), but is inside solid"
        # - point halfway between radii should be solid
        mid_r = (outer_r + inner_r) / 2.0
        assert solid.isInside((mid_r, 0, 0)), "Mid-radius point should be inside solid material, but is not"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00005358/gpt_generated.stl')
