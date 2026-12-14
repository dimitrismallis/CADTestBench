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
        cyl_height   = 20.0   # short cylinder
        cyl_radius   = 40.0   # large diameter = 80mm
        cyl_diameter = cyl_radius * 2
    
        prism_length = 90.0   # slightly longer than cylinder diameter (80mm)
        prism_width  = 15.0   # narrow
        prism_height = 10.0   # short
    
        # --- Step 1: Create the cylinder centered at origin ---
        # Cylinder centered at (0,0,0) spans z = -10 to +10
        cylinder = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = cylinder.val().BoundingBox()
        vol = cylinder.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Cylinder] Expected BBox: x={cyl_diameter:.2f}, y={cyl_diameter:.2f}, z={cyl_height:.2f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Cylinder] Faces: {cylinder.faces().size()} (expected: 3 for cylinder)")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb.xlen - cyl_diameter) < 0.1 and abs(bb.zlen - cyl_height) < 0.1 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 2: Create the rectangular prism ---
        # The prism sits on top of the cylinder.
        # Cylinder top face is at z = cyl_height/2 = 10.0
        # Prism should sit on top: its bottom at z=10, top at z=10+prism_height=20
        # Center the prism at (0, 0, cyl_height/2 + prism_height/2)
        prism_center_z = cyl_height / 2 + prism_height / 2  # = 10 + 5 = 15
    
        prism = (
            cq.Workplane("XY")
            .box(prism_length, prism_width, prism_height,
                 centered=(True, True, True))
            .translate((0, 0, prism_center_z))
        )
    
        # --- Debug: Step 2 ---
        bb2 = prism.val().BoundingBox()
        vol2 = prism.val().Volume()
        expected_vol2 = prism_length * prism_width * prism_height
        print(f"[Step 2 - Prism] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Prism] Expected BBox: x={prism_length:.2f}, y={prism_width:.2f}, z={prism_height:.2f}")
        print(f"[Step 2 - Prism] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Prism] zmin={bb2.zmin:.2f} (expected {cyl_height/2:.2f}), zmax={bb2.zmax:.2f} (expected {cyl_height/2 + prism_height:.2f})")
        print(f"[Step 2 - Prism] Faces: {prism.faces().size()} (expected: 6 for box)")
        print(f"[Step 2 - Prism] {'PASS' if abs(bb2.xlen - prism_length) < 0.1 and abs(bb2.ylen - prism_width) < 0.1 and abs(bb2.zlen - prism_height) < 0.1 else 'MISMATCH: prism dimensions wrong'}")
    
        # --- Step 3: Union cylinder and prism ---
        result = cylinder.union(prism)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        # The union volume: cylinder + prism - overlap
        # Overlap: the part of the prism inside the cylinder
        # Prism bottom is at z=10 (top of cylinder), so no overlap in Z
        # Actually cylinder goes from z=-10 to z=10, prism from z=10 to z=20
        # They share only the face at z=10, so volume = sum of both
        expected_vol3 = expected_vol + expected_vol2
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Union] Expected BBox: x={prism_length:.2f}, y={cyl_diameter:.2f}, z={cyl_height + prism_height:.2f}")
        print(f"[Step 3 - Union] Volume: {vol3:.2f}, Expected ~{expected_vol3:.2f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 3 - Union] {'PASS' if abs(bb3.xlen - prism_length) < 0.1 and abs(bb3.zlen - (cyl_height + prism_height)) < 0.1 else 'MISMATCH: union bounding box wrong'}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - prism_length) < TOL, \
            f"X extent: expected {prism_length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - cyl_diameter) < TOL, \
            f"Y extent: expected {cyl_diameter}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - (cyl_height + prism_height)) < TOL, \
            f"Z extent: expected {cyl_height + prism_height}, got {bb_final.zlen}"
    
        # Z positioning: cylinder bottom at -cyl_height/2, prism top at cyl_height/2 + prism_height
        assert abs(bb_final.zmin - (-cyl_height / 2)) < TOL, \
            f"Z min: expected {-cyl_height/2}, got {bb_final.zmin}"
        assert abs(bb_final.zmax - (cyl_height / 2 + prism_height)) < TOL, \
            f"Z max: expected {cyl_height/2 + prism_height}, got {bb_final.zmax}"
    
        # Volume check: no overlap since they share only a face
        vol_final = result.val().Volume()
        expected_vol_final = math.pi * cyl_radius**2 * cyl_height + prism_length * prism_width * prism_height
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {vol_final:.2f}"
    
        # Cylindrical face: exactly 1 (the curved side of the cylinder)
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 1, \
            f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        # Prism is longer than cylinder diameter
        assert prism_length > cyl_diameter, \
            f"Prism length {prism_length} should be > cylinder diameter {cyl_diameter}"
    
        # Prism is narrow relative to cylinder
        assert prism_width < cyl_diameter / 2, \
            f"Prism width {prism_width} should be narrow compared to cylinder diameter {cyl_diameter}"
    
        # Prism sits on top: prism bottom at cylinder top face
        prism_bottom_z = cyl_height / 2
        assert abs(bb_final.zmax - (prism_bottom_z + prism_height)) < TOL, \
            f"Prism top z: expected {prism_bottom_z + prism_height}, got {bb_final.zmax}"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00019015/gpt_generated.stl')
