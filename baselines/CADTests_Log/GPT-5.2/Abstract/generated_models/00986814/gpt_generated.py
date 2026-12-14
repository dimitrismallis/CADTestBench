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
        # Parameters (mm)
        L = 80.0      # base length (X)
        W = 30.0      # base width  (Y)
        T = 6.0       # base thickness / extrude height (Z)
    
        boss_d = 10.0
        boss_r = boss_d / 2.0
        boss_h = T     # same amount upwards as the base thickness
    
        # Boss placement: on one end of the rectangle (near +X end)
        end_margin_x = 12.0              # distance from +X edge to boss center
        boss_center_x = (L / 2.0) - end_margin_x
        boss_spacing = 14.0              # center-to-center along Y
        boss_y = boss_spacing / 2.0
    
        # --- Step 1: Base rectangle sketch and extrude ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print(f"[Step 1 - Base] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} (expected: {L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base] Volume: {s1.Volume():.2f} (expected: {L*W*T:.2f})")
        print(f"[Step 1 - Base] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base] PASS={abs(bb1.xlen-L)<1e-3 and abs(bb1.ylen-W)<1e-3 and abs(bb1.zlen-T)<1e-3 and abs(s1.Volume()-L*W*T)/(L*W*T) < 1e-6}")
    
        # --- Step 2: Two circular bosses on one end of the rectangle, extrude upward ---
        # Place two circles next to each other on the top face
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(boss_center_x, +boss_y), (boss_center_x, -boss_y)])
            .circle(boss_r)
            .extrude(boss_h)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_z = T + boss_h
        base_vol = L * W * T
        boss_vol = 2.0 * math.pi * (boss_r ** 2) * boss_h
        expected_vol2 = base_vol + boss_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Bosses] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected z: {expected_z:.2f})")
        print(f"[Step 2 - Bosses] Volume: {s2.Volume():.2f} (expected ~{expected_vol2:.2f})")
        print(f"[Step 2 - Bosses] Faces: {result.faces().size()} (info)")
        print(f"[Step 2 - Bosses] Cylindrical faces: {cyl_faces} (expected: 2 for two bosses)")
        print(f"[Step 2 - Bosses] PASS={abs(bb2.zlen-expected_z)<1e-3 and (abs(s2.Volume()-expected_vol2)/expected_vol2)<0.02 and cyl_faces==2}")
    
        # --- Final object verification ---
        TOL = 1e-3
        s = result.val()
        bb = s.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (T + boss_h)) < TOL, f"Overall Z height: expected {T+boss_h}, got {bb.zlen}"
    
        # Z min/max location (base starts at z=0 because extrude from XY goes +Z)
        assert abs(bb.zmin - 0.0) < TOL, f"Zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - (T + boss_h)) < TOL, f"Zmax: expected {T+boss_h}, got {bb.zmax}"
    
        # Cylindrical faces (two boss side faces)
        cyl_cnt = result.faces("%Cylinder").size()
        assert cyl_cnt == 2, f"Cylindrical face count: expected 2 (two bosses), got {cyl_cnt}"
    
        # Volume check (approx exact for this simple union)
        expected_vol = (L * W * T) + (2.0 * math.pi * (boss_r ** 2) * boss_h)
        actual_vol = s.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Basic centering sanity: object should be centered in Y about 0
        com = cq.Shape.centerOfMass(s)
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0 due to symmetry, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00986814/gpt_generated.stl')
