import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        cyl_height = 0.468766
        cyl_diameter = 1.31858
        cyl_radius = cyl_diameter / 2.0  # 0.65929
    
        prism_length = 1.5
        prism_width = 0.1875
        prism_height = 0.075
    
        # Cylinder is centered at origin: Z from -cyl_height/2 to +cyl_height/2
        cyl_top_z = cyl_height / 2.0  # 0.234383
    
        # Prism center Z: top of cylinder + half prism height
        prism_center_z = cyl_top_z + prism_height / 2.0  # 0.234383 + 0.0375 = 0.271883
    
        # --- Step 1: Create the cylinder centered at origin ---
        cylinder = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb_cyl = cylinder.val().BoundingBox()
        vol_cyl = cylinder.val().Volume()
        expected_vol_cyl = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb_cyl.xlen:.6f}, y={bb_cyl.ylen:.6f}, z={bb_cyl.zlen:.6f}")
        print(f"[Step 1 - Cylinder] Expected:    x={cyl_diameter:.6f}, y={cyl_diameter:.6f}, z={cyl_height:.6f}")
        print(f"[Step 1 - Cylinder] Volume: {vol_cyl:.6f} (expected: {expected_vol_cyl:.6f})")
        print(f"[Step 1 - Cylinder] Faces: {cylinder.faces().size()} (expected: 3 for a cylinder)")
        print(f"[Step 1 - Cylinder] Z range: {bb_cyl.zmin:.6f} to {bb_cyl.zmax:.6f}")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb_cyl.xlen - cyl_diameter) < 0.001 and abs(bb_cyl.zlen - cyl_height) < 0.001 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 2: Create the rectangular prism ---
        # centered=True means centered at origin by default
        # We need to position it so its bottom face is at cyl_top_z
        # Use centered=(True, True, False) so Z starts at 0, then translate up
        prism = (
            cq.Workplane("XY")
            .box(prism_length, prism_width, prism_height, centered=(True, True, False))
            .translate((0, 0, cyl_top_z))
        )
    
        # --- Debug: Step 2 ---
        bb_prism = prism.val().BoundingBox()
        vol_prism = prism.val().Volume()
        expected_vol_prism = prism_length * prism_width * prism_height
        print(f"[Step 2 - Prism] BoundingBox: x={bb_prism.xlen:.6f}, y={bb_prism.ylen:.6f}, z={bb_prism.zlen:.6f}")
        print(f"[Step 2 - Prism] Expected:    x={prism_length:.6f}, y={prism_width:.6f}, z={prism_height:.6f}")
        print(f"[Step 2 - Prism] Volume: {vol_prism:.6f} (expected: {expected_vol_prism:.6f})")
        print(f"[Step 2 - Prism] Z range: {bb_prism.zmin:.6f} to {bb_prism.zmax:.6f}")
        print(f"[Step 2 - Prism] Expected Z range: {cyl_top_z:.6f} to {cyl_top_z + prism_height:.6f}")
        print(f"[Step 2 - Prism] Center X: {bb_prism.xmin + bb_prism.xlen/2:.6f} (expected: 0.0)")
        print(f"[Step 2 - Prism] Center Y: {bb_prism.ymin + bb_prism.ylen/2:.6f} (expected: 0.0)")
        print(f"[Step 2 - Prism] {'PASS' if abs(bb_prism.xlen - prism_length) < 0.001 and abs(bb_prism.ylen - prism_width) < 0.001 and abs(bb_prism.zlen - prism_height) < 0.001 else 'MISMATCH: prism dimensions wrong'}")
    
        # --- Step 3: Union the cylinder and prism ---
        result = cylinder.union(prism)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # The union volume = cylinder vol + prism vol (they only touch at a surface, no overlap)
        expected_vol_union = expected_vol_cyl + expected_vol_prism
        print(f"[Step 3 - Union] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Union] Expected Z total: {cyl_height + prism_height:.6f}")
        print(f"[Step 3 - Union] Z range: {bb.zmin:.6f} to {bb.zmax:.6f}")
        print(f"[Step 3 - Union] Volume: {vol:.6f} (expected ~{expected_vol_union:.6f})")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        # X extent: max of cylinder diameter and prism length
        expected_xlen = max(cyl_diameter, prism_length)
        print(f"[Step 3 - Union] Expected X extent: {expected_xlen:.6f} (prism is wider)")
        print(f"[Step 3 - Union] {'PASS' if abs(bb.xlen - expected_xlen) < 0.001 else 'MISMATCH: X extent wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Overall bounding box
        bb_final = result.val().BoundingBox()
    
        # X: max of cylinder diameter (1.31858) and prism length (1.5) → 1.5
        expected_xlen_final = max(cyl_diameter, prism_length)
        assert abs(bb_final.xlen - expected_xlen_final) < TOL, \
            f"X extent: expected {expected_xlen_final:.6f}, got {bb_final.xlen:.6f}"
    
        # Y: max of cylinder diameter (1.31858) and prism width (0.1875) → 1.31858
        expected_ylen_final = max(cyl_diameter, prism_width)
        assert abs(bb_final.ylen - expected_ylen_final) < TOL, \
            f"Y extent: expected {expected_ylen_final:.6f}, got {bb_final.ylen:.6f}"
    
        # Z: cylinder height + prism height
        expected_zlen_final = cyl_height + prism_height
        assert abs(bb_final.zlen - expected_zlen_final) < TOL, \
            f"Z extent: expected {expected_zlen_final:.6f}, got {bb_final.zlen:.6f}"
    
        # Z min should be -cyl_height/2
        assert abs(bb_final.zmin - (-cyl_height / 2.0)) < TOL, \
            f"Z min: expected {-cyl_height/2.0:.6f}, got {bb_final.zmin:.6f}"
    
        # Z max should be cyl_height/2 + prism_height
        expected_zmax = cyl_height / 2.0 + prism_height
        assert abs(bb_final.zmax - expected_zmax) < TOL, \
            f"Z max: expected {expected_zmax:.6f}, got {bb_final.zmax:.6f}"
    
        # Volume: cylinder + prism (no overlap since they only share a surface)
        vol_final = result.val().Volume()
        expected_vol_final = math.pi * cyl_radius**2 * cyl_height + prism_length * prism_width * prism_height
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {vol_final:.6f}"
    
        # Cylindrical faces: at least 1 (the curved surface of the cylinder)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, \
            f"Cylindrical faces: expected >= 1, got {cyl_faces}"
    
        # Center of mass should be near X=0, Y=0 (symmetric about Z axis)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x:.6f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y:.6f}"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"[Final Verification] Bounding box: {bb_final.xlen:.6f} x {bb_final.ylen:.6f} x {bb_final.zlen:.6f}")
        print(f"[Final Verification] Volume: {vol_final:.6f}")
        print(f"[Final Verification] Center of mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00019015/gpt_generated.stl')
