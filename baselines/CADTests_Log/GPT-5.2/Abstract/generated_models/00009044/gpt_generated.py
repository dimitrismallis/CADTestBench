import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm) - "short but very large diameter"
        outer_d = 120.0
        height = 12.0
    
        # "small circular cutout at the center"
        cutout_d = 10.0
    
        TOL = 1e-3
    
        # --- Step 1: Base cylinder (large diameter, short height) ---
        result = cq.Workplane("XY").cylinder(height, outer_d / 2.0)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * (outer_d / 2.0) ** 2 * height
        print("[Step 1 - Base cylinder] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) mm")
        print(f"[Step 1 - Base cylinder] Expected approx: ({outer_d:.3f}, {outer_d:.3f}, {height:.3f}) mm")
        print(f"[Step 1 - Base cylinder] Volume: {s1.Volume():.3f} mm^3 (expected ~{expected_vol1:.3f})")
        print(f"[Step 1 - Base cylinder] Faces total: {result.faces().size()} (expected: 3)")
        print(f"[Step 1 - Base cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        pass_dims_1 = (abs(bb1.xlen - outer_d) < 0.05 and abs(bb1.ylen - outer_d) < 0.05 and abs(bb1.zlen - height) < 0.05)
        print(f"[Step 1 - Base cylinder] {'PASS' if pass_dims_1 else 'MISMATCH: cylinder dimensions not as expected'}")
    
        # --- Step 2: Center cutout (small circular through-hole) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(cutout_d)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        hole_vol = math.pi * (cutout_d / 2.0) ** 2 * height
        expected_vol2 = expected_vol1 - hole_vol
        print("[Step 2 - Center cutout] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) mm")
        print(f"[Step 2 - Center cutout] Expected unchanged BB: ({outer_d:.3f}, {outer_d:.3f}, {height:.3f}) mm")
        print(f"[Step 2 - Center cutout] Volume: {s2.Volume():.3f} mm^3 (expected ~{expected_vol2:.3f})")
        print(f"[Step 2 - Center cutout] Faces total: {result.faces().size()} (expected: 4)")
        print(f"[Step 2 - Center cutout] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2 outer+inner)")
        # Quick sanity: point on axis should be outside (in the hole); point away from axis should be inside
        inside_off_axis = s2.isInside((outer_d/4.0, 0, 0), tolerance=1e-6)
        inside_on_axis = s2.isInside((0, 0, 0), tolerance=1e-6)
        print(f"[Step 2 - Center cutout] isInside(point at r=outer_d/4): {inside_off_axis} (expected: True)")
        print(f"[Step 2 - Center cutout] isInside(point on axis): {inside_on_axis} (expected: False due to cutout)")
        pass_dims_2 = (abs(bb2.xlen - outer_d) < 0.05 and abs(bb2.ylen - outer_d) < 0.05 and abs(bb2.zlen - height) < 0.05)
        pass_cyl_2 = (result.faces("%Cylinder").size() >= 2)
        print(f"[Step 2 - Center cutout] {'PASS' if (pass_dims_2 and pass_cyl_2 and inside_off_axis and (not inside_on_axis)) else 'MISMATCH: cutout may be wrong'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - outer_d) < 0.05, f"Overall X size: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < 0.05, f"Overall Y size: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < 0.05, f"Overall Z size: expected {height}, got {bb.zlen}"
    
        # Should be centered on origin (cylinder is centered by default)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, f"Center: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
    
        # Feature presence: two cylindrical faces (outer wall + inner hole wall)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical face count: expected 2 (outer+inner), got {cyl_faces}"
    
        # Volume check (within a small relative tolerance)
        expected_final_vol = math.pi * (outer_d / 2.0) ** 2 * height - math.pi * (cutout_d / 2.0) ** 2 * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_final_vol) / expected_final_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_final_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Hole sanity via isInside
        assert solid.isInside((0, 0, 0), tolerance=1e-6) is False, "Hole check: expected (0,0,0) to be in cutout (not inside solid)"
        assert solid.isInside((outer_d/4.0, 0, 0), tolerance=1e-6) is True, "Material check: expected off-axis point to be inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00009044/gpt_generated.stl')
