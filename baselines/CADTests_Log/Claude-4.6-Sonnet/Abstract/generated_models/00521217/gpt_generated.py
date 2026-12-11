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
        large_radius = 10.0
        large_height = 20.0
        small_radius = large_radius / 2.0        # half diameter = 5.0
        small_height = large_height * 5.0        # five times length = 100.0
    
        print(f"[Params] Large cylinder: radius={large_radius}, height={large_height}")
        print(f"[Params] Small cylinder: radius={small_radius}, height={small_height}")
    
        # --- Step 1: Create the large cylinder (centered at origin) ---
        # cylinder() centers by default: z from -large_height/2 to +large_height/2
        large_cyl = cq.Workplane("XY").cylinder(large_height, large_radius)
    
        # --- Debug: Step 1 ---
        bb1 = large_cyl.val().BoundingBox()
        vol1 = large_cyl.val().Volume()
        expected_vol1 = math.pi * large_radius**2 * large_height
        face_count1 = large_cyl.faces().size()
        print(f"[Step 1 - Large Cylinder] BoundingBox: x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f}")
        print(f"[Step 1 - Large Cylinder] Expected BBox: x={2*large_radius:.3f}, y={2*large_radius:.3f}, z={large_height:.3f}")
        print(f"[Step 1 - Large Cylinder] Volume: {vol1:.3f}, Expected: {expected_vol1:.3f}")
        print(f"[Step 1 - Large Cylinder] Faces: {face_count1} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Large Cylinder] zmin={bb1.zmin:.3f}, zmax={bb1.zmax:.3f}")
        print(f"[Step 1 - Large Cylinder] {'PASS' if abs(bb1.zlen - large_height) < 0.01 and abs(vol1 - expected_vol1) < 0.1 else 'MISMATCH'}")
    
        # --- Step 2: Create the small cylinder on the bottom of the large cylinder ---
        # Large cylinder bottom is at z = -large_height/2 = -10
        # Small cylinder should extend downward from z=-10 to z=-10-small_height = -110
        # We place the small cylinder centered at z = -10 - small_height/2 = -60
        small_cyl_center_z = -large_height / 2.0 - small_height / 2.0  # = -10 - 50 = -60
    
        small_cyl = (
            cq.Workplane("XY")
            .workplane(offset=small_cyl_center_z)
            .cylinder(small_height, small_radius)
        )
    
        # --- Debug: Step 2 ---
        bb2 = small_cyl.val().BoundingBox()
        vol2 = small_cyl.val().Volume()
        expected_vol2 = math.pi * small_radius**2 * small_height
        face_count2 = small_cyl.faces().size()
        print(f"[Step 2 - Small Cylinder] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Small Cylinder] Expected BBox: x={2*small_radius:.3f}, y={2*small_radius:.3f}, z={small_height:.3f}")
        print(f"[Step 2 - Small Cylinder] Volume: {vol2:.3f}, Expected: {expected_vol2:.3f}")
        print(f"[Step 2 - Small Cylinder] Faces: {face_count2} (expected 3: top, bottom, curved)")
        print(f"[Step 2 - Small Cylinder] zmin={bb2.zmin:.3f}, zmax={bb2.zmax:.3f}")
        expected_zmin = -large_height / 2.0 - small_height   # -110
        expected_zmax = -large_height / 2.0                   # -10
        print(f"[Step 2 - Small Cylinder] Expected zmin={expected_zmin:.3f}, zmax={expected_zmax:.3f}")
        print(f"[Step 2 - Small Cylinder] {'PASS' if abs(bb2.zmin - expected_zmin) < 0.01 and abs(bb2.zmax - expected_zmax) < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Union the two cylinders ---
        result = large_cyl.union(small_cyl)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol1 + expected_vol2  # no overlap since they share only a face
        face_count3 = result.faces().size()
        cyl_faces3 = result.faces("%Cylinder").size()
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.3f}, y={bb3.ylen:.3f}, z={bb3.zlen:.3f}")
        print(f"[Step 3 - Union] Expected BBox: x={2*large_radius:.3f}, y={2*large_radius:.3f}, z={large_height + small_height:.3f}")
        print(f"[Step 3 - Union] Volume: {vol3:.3f}, Expected: {expected_vol3:.3f}")
        print(f"[Step 3 - Union] Total faces: {face_count3}")
        print(f"[Step 3 - Union] Cylindrical faces: {cyl_faces3} (expected 2: one per cylinder)")
        print(f"[Step 3 - Union] zmin={bb3.zmin:.3f} (expected {-large_height/2 - small_height:.3f})")
        print(f"[Step 3 - Union] zmax={bb3.zmax:.3f} (expected {large_height/2:.3f})")
        print(f"[Step 3 - Union] {'PASS' if abs(bb3.zlen - (large_height + small_height)) < 0.01 else 'MISMATCH: total height wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = result.val().BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - 2 * large_radius) < TOL, \
            f"X extent: expected {2*large_radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * large_radius) < TOL, \
            f"Y extent: expected {2*large_radius}, got {bb.ylen}"
        assert abs(bb.zlen - (large_height + small_height)) < TOL, \
            f"Total height: expected {large_height + small_height}, got {bb.zlen}"
    
        # Z extents: large cyl top at +10, small cyl bottom at -110
        assert abs(bb.zmax - large_height / 2.0) < TOL, \
            f"zmax: expected {large_height/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - (-large_height / 2.0 - small_height)) < TOL, \
            f"zmin: expected {-large_height/2.0 - small_height}, got {bb.zmin}"
    
        # Volume: sum of both cylinders (they share only a face, no volumetric overlap)
        expected_total_vol = math.pi * large_radius**2 * large_height + math.pi * small_radius**2 * small_height
        assert abs(result.val().Volume() - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected ~{expected_total_vol:.2f}, got {result.val().Volume():.2f}"
    
        # Cylindrical faces: 2 (one for each cylinder's lateral surface)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Small cylinder has half the diameter of large cylinder
        # Check via bounding box of cylindrical faces
        cyl_faces = result.faces("%Cylinder").vals()
        cyl_face_xlen = [f.BoundingBox().xlen for f in cyl_faces]
        cyl_face_xlen_sorted = sorted(cyl_face_xlen)
        assert abs(cyl_face_xlen_sorted[0] - 2 * small_radius) < TOL, \
            f"Small cyl diameter: expected {2*small_radius}, got {cyl_face_xlen_sorted[0]}"
        assert abs(cyl_face_xlen_sorted[1] - 2 * large_radius) < TOL, \
            f"Large cyl diameter: expected {2*large_radius}, got {cyl_face_xlen_sorted[1]}"
    
        # Diameter ratio: large is 2× small (half diameter)
        assert abs(cyl_face_xlen_sorted[1] / cyl_face_xlen_sorted[0] - 2.0) < 0.01, \
            f"Diameter ratio: expected 2.0, got {cyl_face_xlen_sorted[1] / cyl_face_xlen_sorted[0]}"
    
        # Height ratio: small is 5× large
        cyl_face_zlen = sorted([f.BoundingBox().zlen for f in cyl_faces])
        assert abs(cyl_face_zlen[1] / cyl_face_zlen[0] - 5.0) < 0.01, \
            f"Height ratio: expected 5.0, got {cyl_face_zlen[1] / cyl_face_zlen[0]}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00521217/gpt_generated.stl')
