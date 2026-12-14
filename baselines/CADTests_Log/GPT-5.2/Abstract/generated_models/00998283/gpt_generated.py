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
        bottom_w = 60.0   # bottom base width (X direction)
        top_w = 30.0      # top base width (X direction)
        trap_h = 20.0     # trapezium height (Y direction)
        length = 200.0    # extrusion length (Z direction) - "large amount"
    
        TOL = 1e-2
    
        # Trapezium coordinates (isosceles about X=0; bottom base at y=-h/2, top base at y=+h/2)
        x1 = -bottom_w / 2.0
        x2 =  bottom_w / 2.0
        x3 =  top_w / 2.0
        x4 = -top_w / 2.0
        yb = -trap_h / 2.0
        yt =  trap_h / 2.0
    
        expected_area = (bottom_w + top_w) * 0.5 * trap_h
    
        # --- Step 1: Create trapezium sketch and inspect it via a known-thickness extrusion ---
        inspect_thk = 1.0
        profile_inspect = (
            cq.Workplane("XY")
            .moveTo(x1, yb)
            .lineTo(x2, yb)
            .lineTo(x3, yt)
            .lineTo(x4, yt)
            .close()
            .extrude(inspect_thk, combine=False)
        )
    
        # --- Debug: Step 1 ---
        s1 = profile_inspect.val()
        bb1 = s1.BoundingBox()
        expected_vol_step1 = expected_area * inspect_thk
        print("[Step 1 - Trapezium profile (inspection prism)]")
        print(f"  BoundingBox: x={bb1.xlen:.2f} (exp {bottom_w:.2f}), y={bb1.ylen:.2f} (exp {trap_h:.2f}), z={bb1.zlen:.2f} (exp {inspect_thk:.2f})")
        print(f"  Volume: {s1.Volume():.2f} (exp ~{expected_vol_step1:.2f})")
        print(f"  Faces total: {profile_inspect.faces().size()} (exp 6)")
        print(f"  Planar faces: {profile_inspect.faces('%Plane').size()} (exp 6)")
        print("  " + (
            "PASS" if (
                abs(bb1.xlen - bottom_w) < TOL and
                abs(bb1.ylen - trap_h) < TOL and
                abs(bb1.zlen - inspect_thk) < TOL and
                abs(s1.Volume() - expected_vol_step1) / expected_vol_step1 < 1e-9
            ) else "MISMATCH: inspection prism not matching expected geometry"
        ))
    
        # --- Step 2: Extrude trapezium by a large amount to create long prism ---
        result = (
            cq.Workplane("XY")
            .moveTo(x1, yb)
            .lineTo(x2, yb)
            .lineTo(x3, yt)
            .lineTo(x4, yt)
            .close()
            .extrude(length)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol = expected_area * length
        print("[Step 2 - Long trapezoidal prism]")
        print(f"  BoundingBox: x={bb2.xlen:.2f} (exp {bottom_w:.2f}), y={bb2.ylen:.2f} (exp {trap_h:.2f}), z={bb2.zlen:.2f} (exp {length:.2f})")
        print(f"  Volume: {s2.Volume():.2f} (exp ~{expected_vol:.2f})")
        print(f"  Faces total: {result.faces().size()} (exp 6)")
        print(f"  Planar faces: {result.faces('%Plane').size()} (exp 6)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (exp 0)")
        print("  " + (
            "PASS" if (
                abs(bb2.xlen - bottom_w) < TOL and
                abs(bb2.ylen - trap_h) < TOL and
                abs(bb2.zlen - length) < TOL
            ) else "MISMATCH: long prism dims not as expected"
        ))
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Overall dimensions
        assert abs(bb.xlen - bottom_w) < TOL, f"Overall X length: expected {bottom_w}, got {bb.xlen}"
        assert abs(bb.ylen - trap_h) < TOL, f"Overall Y length: expected {trap_h}, got {bb.ylen}"
        assert abs(bb.zlen - length) < TOL, f"Overall Z length: expected {length}, got {bb.zlen}"
    
        # Face types/counts: trapezoidal prism should be 6 planar faces
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check: area(trapezium) * length
        assert abs(vol - expected_vol) / expected_vol < 1e-9, f"Volume: expected {expected_vol}, got {vol}"
    
        # Center of mass checks:
        # - symmetry only about X=0 (isosceles trapezium), so COM.x ~ 0
        # - prism along +Z from z=0..length so COM.z ~ length/2
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < 1e-8, f"Center of mass X: expected ~0 (isosceles symmetry), got {com.x}"
        assert abs(com.z - length / 2.0) < 1e-8, f"Center of mass Z: expected {length/2.0}, got {com.z}"
    
        # Expected trapezoid centroid location along height:
        # distance from bottom base = h*(b + 2a)/(3*(a + b)), where:
        # a = top_w, b = bottom_w, h = trap_h
        a = top_w
        b = bottom_w
        h = trap_h
        y_from_bottom = h * (b + 2.0 * a) / (3.0 * (a + b))
        expected_com_y = yb + y_from_bottom  # bottom base is at y=yb
        assert abs(com.y - expected_com_y) < 1e-8, f"Center of mass Y: expected {expected_com_y}, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00998283/gpt_generated.stl')
