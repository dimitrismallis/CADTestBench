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
        # --- Parameters ---
        length   = 1.23418
        width    = 0.617188
        height   = 0.75
        cyl_h    = 0.140625
        cyl_d    = 0.380469
        cyl_r    = cyl_d / 2.0       # 0.190234
        padding  = 0.118359
    
        # Cylinder X positions: centers are at half_len - padding from each edge
        # "spaced apart by a distance that includes padding from the edges of the length"
        # spacing between centers = length - 2*padding
        # each center at ±(length/2 - padding) from origin
        half_len = length / 2.0      # 0.61709
        cyl_x    = half_len - padding  # 0.498731
    
        # Cylinder Z center: bottom of prism is at -height/2 = -0.375
        # Cylinders hang below, so center at -0.375 - cyl_h/2
        cyl_z    = -(height / 2.0) - (cyl_h / 2.0)   # -0.375 - 0.070313 = -0.445313
    
        # The cylinders extend beyond the prism in X by: cyl_r - padding
        cyl_overhang = cyl_r - padding   # 0.190234 - 0.118359 = 0.071875
        # So total X extent of combined object:
        expected_combined_xlen = length + 2 * cyl_overhang  # 1.23418 + 2*0.071875 = 1.37793
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        print(f"[Step 1 - Base prism] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base prism] Expected:    x={length:.5f}, y={width:.5f}, z={height:.5f}")
        print(f"[Step 1 - Base prism] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base prism] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base prism] {'PASS' if abs(bb.xlen - length) < 0.001 and abs(bb.ylen - width) < 0.001 and abs(bb.zlen - height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create left cylinder ---
        # Cylinder bottom face starts at: cyl_z - cyl_h/2
        cyl_bottom_z = cyl_z - cyl_h / 2.0   # = -(height/2 + cyl_h) = -0.515625
        cyl_left = (
            cq.Workplane("XY")
            .workplane(offset=cyl_bottom_z)
            .center(-cyl_x, 0)
            .circle(cyl_r)
            .extrude(cyl_h)
        )
    
        # --- Debug: Step 2 (left cylinder alone) ---
        bb2 = cyl_left.val().BoundingBox()
        vol2 = cyl_left.val().Volume()
        expected_cyl_vol = math.pi * cyl_r**2 * cyl_h
        print(f"\n[Step 2 - Left cylinder] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Left cylinder] Expected diameter: {cyl_d:.5f}, height: {cyl_h:.5f}")
        print(f"[Step 2 - Left cylinder] Volume: {vol2:.6f} (expected: {expected_cyl_vol:.6f})")
        print(f"[Step 2 - Left cylinder] Center Z: {bb2.zmin + bb2.zlen/2:.5f} (expected: {cyl_z:.5f})")
        print(f"[Step 2 - Left cylinder] Center X: {bb2.xmin + bb2.xlen/2:.5f} (expected: {-cyl_x:.5f})")
        print(f"[Step 2 - Left cylinder] {'PASS' if abs(bb2.xlen - cyl_d) < 0.001 and abs(bb2.ylen - cyl_d) < 0.001 and abs(bb2.zlen - cyl_h) < 0.001 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 3: Create right cylinder ---
        cyl_right = (
            cq.Workplane("XY")
            .workplane(offset=cyl_bottom_z)
            .center(cyl_x, 0)
            .circle(cyl_r)
            .extrude(cyl_h)
        )
    
        # --- Debug: Step 3 (right cylinder alone) ---
        bb3 = cyl_right.val().BoundingBox()
        vol3 = cyl_right.val().Volume()
        print(f"\n[Step 3 - Right cylinder] BoundingBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Right cylinder] Volume: {vol3:.6f} (expected: {expected_cyl_vol:.6f})")
        print(f"[Step 3 - Right cylinder] Center Z: {bb3.zmin + bb3.zlen/2:.5f} (expected: {cyl_z:.5f})")
        print(f"[Step 3 - Right cylinder] Center X: {bb3.xmin + bb3.xlen/2:.5f} (expected: {cyl_x:.5f})")
        print(f"[Step 3 - Right cylinder] {'PASS' if abs(bb3.xlen - cyl_d) < 0.001 and abs(bb3.ylen - cyl_d) < 0.001 and abs(bb3.zlen - cyl_h) < 0.001 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 4: Union all three parts ---
        result = result.union(cyl_left).union(cyl_right)
    
        # --- Debug: Step 4 (combined) ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        # Cylinders partially overlap with prism in Z (top of cylinder = bottom of prism)
        # They are tangent, so volume = prism + 2*cylinders (no overlap volume)
        expected_total_vol = expected_vol + 2 * expected_cyl_vol
        print(f"\n[Step 4 - Combined] BoundingBox: x={bb4.xlen:.5f}, y={bb4.ylen:.5f}, z={bb4.zlen:.5f}")
        print(f"[Step 4 - Combined] Expected X: {expected_combined_xlen:.5f}, Y: {width:.5f}, Z: {height + cyl_h:.5f}")
        print(f"[Step 4 - Combined] Volume: {vol4:.6f} (expected ~{expected_total_vol:.6f})")
        print(f"[Step 4 - Combined] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2)")
        print(f"[Step 4 - Combined] Total faces: {result.faces().size()}")
        print(f"[Step 4 - Combined] Z range: [{bb4.zmin:.5f}, {bb4.zmax:.5f}]")
        print(f"[Step 4 - Combined] Expected Z range: [{-(height/2 + cyl_h):.5f}, {height/2:.5f}]")
        print(f"[Step 4 - Combined] X range: [{bb4.xmin:.5f}, {bb4.xmax:.5f}]")
        print(f"[Step 4 - Combined] Expected X range: [{-(expected_combined_xlen/2):.5f}, {expected_combined_xlen/2:.5f}]")
        xlen_ok = abs(bb4.xlen - expected_combined_xlen) < 0.001
        ylen_ok = abs(bb4.ylen - width) < 0.001
        zlen_ok = abs(bb4.zlen - (height + cyl_h)) < 0.001
        print(f"[Step 4 - Combined] {'PASS' if xlen_ok and ylen_ok and zlen_ok else 'MISMATCH: combined bounding box wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
    
        # X bounding box: cylinders extend beyond prism by (cyl_r - padding) on each side
        assert abs(bb_f.xlen - expected_combined_xlen) < TOL, \
            f"X length: expected {expected_combined_xlen:.5f} (prism + cylinder overhangs), got {bb_f.xlen:.5f}"
    
        # Y bounding box: cylinders are within prism width (cyl_d=0.380469 < width=0.617188)
        assert abs(bb_f.ylen - width) < TOL, \
            f"Y width: expected {width:.5f}, got {bb_f.ylen:.5f}"
    
        # Z bounding box: prism height + cylinder height below
        expected_total_z = height + cyl_h
        assert abs(bb_f.zlen - expected_total_z) < TOL, \
            f"Z total height: expected {expected_total_z:.5f}, got {bb_f.zlen:.5f}"
    
        # Z extents: top of prism at +height/2, bottom of cylinders at -(height/2 + cyl_h)
        assert abs(bb_f.zmax - height / 2.0) < TOL, \
            f"Z max: expected {height/2.0:.5f}, got {bb_f.zmax:.5f}"
        assert abs(bb_f.zmin - (-(height / 2.0 + cyl_h))) < TOL, \
            f"Z min: expected {-(height/2.0 + cyl_h):.5f}, got {bb_f.zmin:.5f}"
    
        # Volume check: prism + 2 full cylinders (tangent at bottom face, no overlap)
        vol_f = result.val().Volume()
        expected_vol_f = length * width * height + 2 * math.pi * cyl_r**2 * cyl_h
        vol_tol_frac = 0.02
        assert abs(vol_f - expected_vol_f) / expected_vol_f < vol_tol_frac, \
            f"Volume: expected ~{expected_vol_f:.5f}, got {vol_f:.5f}"
    
        # Cylindrical faces: 2 cylinders → 2 curved side faces
        n_cyl_faces = result.faces('%Cylinder').size()
        assert n_cyl_faces == 2, \
            f"Cylindrical faces: expected 2, got {n_cyl_faces}"
    
        # Symmetry: center of mass should be near x=0, y=0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x:.5f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y:.5f}"
    
        # Cylinder centers in X should be symmetric at ±cyl_x
        # Check via bounding box symmetry
        assert abs(bb_f.xmin + bb_f.xmax) < TOL, \
            f"X symmetry: xmin+xmax should be ~0, got {bb_f.xmin + bb_f.xmax:.5f}"
    
        # Cylinders are below the prism (zmin < -height/2)
        assert bb_f.zmin < -(height / 2.0) - TOL, \
            f"Cylinders should extend below prism: zmin={bb_f.zmin:.5f} should be < {-(height/2.0):.5f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520321/gpt_generated.stl')
