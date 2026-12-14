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
        length = 40.0   # box length (X)
        width  = 20.0   # box width (Y), length = 2 * width
        height = 10.0   # box height (Z)
    
        # Cylinder dimensions: 1/4th the size of the rectangular prism
        # Interpret as: cylinder diameter = width/2 = 10 (1/4 of length)
        # cylinder height = height/4 = 2.5
        cyl_radius = width / 4.0    # = 5.0  (diameter = 10 = length/4)
        cyl_height = height / 2.0   # = 5.0  (visible stud height)
    
        # Spacing: two cylinders symmetric about center along length axis
        # Place at x = ±(length/4) = ±10
        cyl_offset_x = length / 4.0  # = 10.0
    
        # --- Step 1: Rectangular prism (base block) ---
        base = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = length * width * height
        face_count = base.faces().size()
        print(f"[Step 1 - Base Box] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Box] Expected:    x={length:.2f}, y={width:.2f}, z={height:.2f}")
        print(f"[Step 1 - Base Box] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base Box] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base Box] Length == 2*Width: {abs(bb.xlen - 2*bb.ylen) < 0.01}")
        print(f"[Step 1 - Base Box] {'PASS' if abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Add first cylinder (stud) at (-cyl_offset_x, 0) on top face ---
        # We'll build both cylinders by working on the top face
        # Use .union() approach: create cylinders separately and union them
    
        # Cylinder 1: at x = -cyl_offset_x, y = 0, sitting on top of base (z = height/2 to height/2 + cyl_height)
        cyl1 = (
            cq.Workplane("XY")
            .workplane(offset=height / 2.0)   # top of base box (box is centered at z=0, so top is at z=height/2)
            .center(-cyl_offset_x, 0)
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 2 ---
        bb1 = cyl1.val().BoundingBox()
        vol1 = cyl1.val().Volume()
        expected_vol1 = math.pi * cyl_radius**2 * cyl_height
        print(f"\n[Step 2 - Cylinder 1] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 2 - Cylinder 1] Expected diameter: {2*cyl_radius:.2f}, height: {cyl_height:.2f}")
        print(f"[Step 2 - Cylinder 1] Volume: {vol1:.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 2 - Cylinder 1] Center X: {bb1.xmin + bb1.xlen/2:.2f} (expected: {-cyl_offset_x:.2f})")
        print(f"[Step 2 - Cylinder 1] {'PASS' if abs(bb1.xlen - 2*cyl_radius) < 0.01 and abs(bb1.zlen - cyl_height) < 0.01 else 'MISMATCH: cylinder 1 dimensions wrong'}")
    
        # --- Step 3: Add second cylinder (stud) at (+cyl_offset_x, 0) on top face ---
        cyl2 = (
            cq.Workplane("XY")
            .workplane(offset=height / 2.0)
            .center(cyl_offset_x, 0)
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 3 ---
        bb2 = cyl2.val().BoundingBox()
        vol2 = cyl2.val().Volume()
        expected_vol2 = math.pi * cyl_radius**2 * cyl_height
        print(f"\n[Step 3 - Cylinder 2] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 3 - Cylinder 2] Expected diameter: {2*cyl_radius:.2f}, height: {cyl_height:.2f}")
        print(f"[Step 3 - Cylinder 2] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 3 - Cylinder 2] Center X: {bb2.xmin + bb2.xlen/2:.2f} (expected: {cyl_offset_x:.2f})")
        print(f"[Step 3 - Cylinder 2] Symmetry check (|cx1| == |cx2|): {abs(abs(bb1.xmin + bb1.xlen/2) - abs(bb2.xmin + bb2.xlen/2)) < 0.01}")
        print(f"[Step 3 - Cylinder 2] {'PASS' if abs(bb2.xlen - 2*cyl_radius) < 0.01 and abs(bb2.zlen - cyl_height) < 0.01 else 'MISMATCH: cylinder 2 dimensions wrong'}")
    
        # --- Step 4: Union all three parts ---
        result = base.union(cyl1).union(cyl2)
    
        # --- Debug: Step 4 ---
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
        expected_total_vol = (length * width * height) + 2 * (math.pi * cyl_radius**2 * cyl_height)
        cyl_faces = result.faces("%Cylinder").size()
        planar_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        print(f"\n[Step 4 - Union] BoundingBox: x={bb_final.xlen:.2f}, y={bb_final.ylen:.2f}, z={bb_final.zlen:.2f}")
        print(f"[Step 4 - Union] Expected: x={length:.2f}, y={width:.2f}, z={height + cyl_height:.2f}")
        print(f"[Step 4 - Union] Volume: {vol_final:.2f} (expected ~{expected_total_vol:.2f})")
        print(f"[Step 4 - Union] Total faces: {total_faces}")
        print(f"[Step 4 - Union] Cylindrical faces: {cyl_faces} (expected: 2 curved sides)")
        print(f"[Step 4 - Union] Planar faces: {planar_faces}")
        print(f"[Step 4 - Union] Z extent: {bb_final.zlen:.2f} (expected: {height + cyl_height:.2f})")
        print(f"[Step 4 - Union] {'PASS' if abs(bb_final.xlen - length) < 0.01 and abs(bb_final.ylen - width) < 0.01 and abs(bb_final.zlen - (height + cyl_height)) < 0.01 else 'MISMATCH: final bounding box wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - length) < TOL, \
            f"Final X (length): expected {length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - width) < TOL, \
            f"Final Y (width): expected {width}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - (height + cyl_height)) < TOL, \
            f"Final Z (height+studs): expected {height + cyl_height}, got {bb.zlen:.4f}"
    
        # Length == 2 * width
        assert abs(bb.xlen - 2 * bb.ylen) < TOL, \
            f"Length should be 2x width: length={bb.xlen:.4f}, 2*width={2*bb.ylen:.4f}"
    
        # Volume check (within 1% tolerance for floating point)
        expected_vol_final = (length * width * height) + 2 * (math.pi * cyl_radius**2 * cyl_height)
        vol_ratio = abs(result.val().Volume() - expected_vol_final) / expected_vol_final
        assert vol_ratio < 0.01, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {result.val().Volume():.2f}, ratio={vol_ratio:.4f}"
    
        # Cylindrical faces: 2 studs = 2 curved side faces
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 2, \
            f"Cylindrical faces: expected 2 (one per stud), got {cyl_face_count}"
    
        # Symmetry: center of mass should be at x=0, y=0 (symmetric)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X should be 0 (symmetric): got {com.x:.4f}"
        assert abs(com.y) < TOL, \
            f"Center of mass Y should be 0 (symmetric): got {com.y:.4f}"
    
        # Bottom face at z = -height/2
        bb_zmin = bb.zmin
        assert abs(bb_zmin - (-height / 2.0)) < TOL, \
            f"Bottom of box at z={-height/2.0}, got {bb_zmin:.4f}"
    
        # Top of studs at z = height/2 + cyl_height
        bb_zmax = bb.zmax
        assert abs(bb_zmax - (height / 2.0 + cyl_height)) < TOL, \
            f"Top of studs at z={height/2.0 + cyl_height}, got {bb_zmax:.4f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520321/gpt_generated.stl')
