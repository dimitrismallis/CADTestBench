import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        base_len = 80.0
        base_wid = 50.0
        base_h = 12.0
    
        tier_len = 60.0
        tier_wid = 30.0
        tier_h = 10.0
    
        TOL = 1e-3
    
        # --- Step 1: Base rectangle sketch + extrude ---
        result = cq.Workplane("XY").rect(base_len, base_wid).extrude(base_h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = base_len * base_wid * base_h
        print("[Step 1 - Base prism] BoundingBox (x,y,z): "
              f"{bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f} "
              f"(expected: {base_len:.3f}, {base_wid:.3f}, {base_h:.3f})")
        print(f"[Step 1 - Base prism] zmin={bb1.zmin:.3f}, zmax={bb1.zmax:.3f} (expected: 0.000, {base_h:.3f})")
        print(f"[Step 1 - Base prism] Volume={s1.Volume():.3f} (expected: {expected_vol1:.3f})")
        print(f"[Step 1 - Base prism] Faces={result.faces().size()} (expected: 6)")
        print("[Step 1 - Base prism] " + (
            "PASS" if (
                abs(bb1.xlen - base_len) < TOL and
                abs(bb1.ylen - base_wid) < TOL and
                abs(bb1.zlen - base_h) < TOL and
                abs(bb1.zmin - 0.0) < TOL
            ) else "MISMATCH: base dimensions/placement"
        ))
    
        # --- Step 2: Smaller centered rectangle on top face + extrude upward ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(tier_len, tier_wid)
            .extrude(tier_h)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_total_h = base_h + tier_h
        expected_vol2 = expected_vol1 + tier_len * tier_wid * tier_h
        print("[Step 2 - Add top tier] BoundingBox (x,y,z): "
              f"{bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f} "
              f"(expected overall: {base_len:.3f}, {base_wid:.3f}, {expected_total_h:.3f})")
        print(f"[Step 2 - Add top tier] zmin={bb2.zmin:.3f}, zmax={bb2.zmax:.3f} (expected: 0.000, {expected_total_h:.3f})")
        print(f"[Step 2 - Add top tier] Volume={s2.Volume():.3f} (expected: {expected_vol2:.3f})")
        print(f"[Step 2 - Add top tier] Faces={result.faces().size()} (note: kernel-dependent; observed often 11)")
        print(f"[Step 2 - Add top tier] Planar faces={result.faces('%Plane').size()} (should equal total faces for this model)")
        com = cq.Shape.centerOfMass(s2)
        print(f"[Step 2 - Add top tier] Center of mass (x,y,z)=({com.x:.3f}, {com.y:.3f}, {com.z:.3f}) (expected x,y near 0)")
        print("[Step 2 - Add top tier] " + (
            "PASS" if (
                abs(bb2.xlen - base_len) < TOL and
                abs(bb2.ylen - base_wid) < TOL and
                abs(bb2.zlen - expected_total_h) < TOL and
                abs(bb2.zmin - 0.0) < TOL and
                abs(bb2.zmax - expected_total_h) < TOL
            ) else "MISMATCH: overall dimensions/height"
        ))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - base_len) < 1e-6, f"X size: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - base_wid) < 1e-6, f"Y size: expected {base_wid}, got {bb.ylen}"
        assert abs(bb.zlen - (base_h + tier_h)) < 1e-6, f"Z size: expected {base_h + tier_h}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 1e-6, f"zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (base_h + tier_h)) < 1e-6, f"zmax: expected {base_h + tier_h}, got {bb.zmax}"
    
        # Volume check (two stacked prisms fused)
        expected_vol = base_len * base_wid * base_h + tier_len * tier_wid * tier_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # All faces should be planar for a purely prismatic model
        total_faces = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == total_faces, f"Planar faces: expected all faces planar; got planar={planar_faces}, total={total_faces}"
        assert total_faces >= 10, f"Face count: expected >=10 for tiered solid, got {total_faces}"
    
        # Exactly one topmost face at zmax and one bottommost face at zmin
        assert result.faces(">Z").size() == 1, f"Topmost faces at zmax: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottommost faces at zmin: expected 1, got {result.faces('<Z').size()}"
    
        # Centering: both rectangles centered on origin => CoM x/y ~ 0
        com_final = cq.Shape.centerOfMass(solid)
        assert abs(com_final.x) < 1e-6, f"Center of mass x: expected ~0, got {com_final.x}"
        assert abs(com_final.y) < 1e-6, f"Center of mass y: expected ~0, got {com_final.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997852/gpt_generated.stl')
