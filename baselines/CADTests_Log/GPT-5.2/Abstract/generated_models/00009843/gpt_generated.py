import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        base_w = 60.0   # X width
        base_d = 30.0   # Y depth
        t1 = 4.0        # base thickness
    
        # Second rectangle: narrower only in X (left/right), same depth in Y
        inset_x_each_side = 4.0
        rect2_w = base_w - 2.0 * inset_x_each_side
        rect2_d = base_d
        t2 = 3.0
    
        # Trapezoid (isosceles), "vertically opposite": wider at the top than at the bottom
        trap_bottom_w = rect2_w          # bottom width matches 2nd rectangle width
        trap_top_w = rect2_w + 6.0       # slightly longer than 2nd rectangle
        trap_h_2d = 18.0                 # trapezoid height in Y direction (in-plane)
        t3 = 3.0
    
        TOL = 1e-2
    
        # --- Step 1: Base rectangle, slight extrude ---
        result = cq.Workplane("XY").rect(base_w, base_d).extrude(t1)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_v1 = base_w * base_d * t1
        print(f"[Step 1 - Base] BB (x,y,z) = ({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f})  expected ({base_w:.2f}, {base_d:.2f}, {t1:.2f})")
        print(f"[Step 1 - Base] Volume = {s1.Volume():.2f}  expected {exp_v1:.2f}")
        print(f"[Step 1 - Base] Faces = {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base] {'PASS' if (abs(bb1.xlen-base_w)<TOL and abs(bb1.ylen-base_d)<TOL and abs(bb1.zlen-t1)<TOL) else 'MISMATCH: base dimensions'}")
    
        # --- Step 2: Second rectangle on top, narrower in X only, slight extrude ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(rect2_w, rect2_d)
            .extrude(t2)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        exp_v2 = exp_v1 + rect2_w * rect2_d * t2
        print(f"[Step 2 - 2nd rect] BB (x,y,z) = ({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected x={base_w:.2f}, y={base_d:.2f}, z={t1+t2:.2f}")
        print(f"[Step 2 - 2nd rect] Volume = {s2.Volume():.2f} expected {exp_v2:.2f}")
        print(f"[Step 2 - 2nd rect] Faces = {result.faces().size()} (expected >= 10 due to step)")
        print(f"[Step 2 - 2nd rect] Planar faces = {result.faces('%Plane').size()} (expected all planar)")
        print(f"[Step 2 - 2nd rect] {'PASS' if (abs(bb2.xlen-base_w)<TOL and abs(bb2.ylen-base_d)<TOL and abs(bb2.zlen-(t1+t2))<TOL) else 'MISMATCH: overall dims after step 2'}")
    
        # --- Step 3: Vertically opposite isosceles trapezoid on top of second rectangle ---
        # Build a trapezoid in the XY plane of the top face:
        # bottom base at y=-trap_h/2, top base at y=+trap_h/2, symmetric about X=0.
        yb = -trap_h_2d / 2.0
        yt =  trap_h_2d / 2.0
        xb = trap_bottom_w / 2.0
        xt = trap_top_w / 2.0
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(-xb, yb)
            .lineTo(xb, yb)
            .lineTo(xt, yt)
            .lineTo(-xt, yt)
            .close()
            .extrude(t3)
        )
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        trap_area = (trap_bottom_w + trap_top_w) * trap_h_2d / 2.0
        exp_v3 = exp_v2 + trap_area * t3
        exp_xlen3 = max(base_w, trap_top_w)  # trapezoid might overhang base in X
        exp_ylen3 = base_d                   # trapezoid is smaller in Y than base_d, so overall Y stays base_d
        exp_zlen3 = t1 + t2 + t3
        print(f"[Step 3 - Trapezoid] BB (x,y,z) = ({bb3.xlen:.2f}, {bb3.ylen:.2f}, {bb3.zlen:.2f}) expected approx ({exp_xlen3:.2f}, {exp_ylen3:.2f}, {exp_zlen3:.2f})")
        print(f"[Step 3 - Trapezoid] Volume = {s3.Volume():.2f} expected {exp_v3:.2f}")
        print(f"[Step 3 - Trapezoid] Faces = {result.faces().size()} (expected >= 14 due to another step)")
        print(f"[Step 3 - Trapezoid] Cylindrical faces = {result.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 3 - Trapezoid] {'PASS' if (abs(bb3.zlen-exp_zlen3)<TOL and abs(bb3.ylen-exp_ylen3)<TOL and abs(bb3.xlen-exp_xlen3)<TOL) else 'MISMATCH: overall dims after step 3'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.zlen - (t1 + t2 + t3)) < TOL, f"Overall height Z: expected {t1+t2+t3}, got {bb.zlen}"
        assert abs(bb.ylen - base_d) < TOL, f"Overall depth Y: expected {base_d}, got {bb.ylen}"
        assert abs(bb.xlen - max(base_w, trap_top_w)) < TOL, f"Overall width X: expected {max(base_w, trap_top_w)}, got {bb.xlen}"
    
        # Placement checks: base should start at z=0 (extrude from XY plane)
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (t1 + t2 + t3)) < TOL, f"Z max: expected {t1+t2+t3}, got {bb.zmax}"
    
        # Face type checks: should be fully prismatic (planar faces only)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
        plane_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert plane_faces == total_faces, f"All faces should be planar: plane={plane_faces}, total={total_faces}"
    
        # Volume check (no overlaps beyond intended unions; this model is stacked with full fusion)
        expected_vol = exp_v3
        actual_vol = final.Volume()
        # allow small tolerance for kernel numeric differences
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, f"Volume: expected ~{expected_vol}, got {actual_vol}"
    
        # Symmetry check: centered on origin in X and Y (overall)
        c = final.CenterOfBoundBox()
        assert abs(c.x) < TOL, f"Center of bounding box X: expected ~0, got {c.x}"
        assert abs(c.y) < TOL, f"Center of bounding box Y: expected ~0, got {c.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00009843/gpt_generated.stl')
