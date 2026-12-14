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
        large_diameter = 0.059646
        large_radius   = large_diameter / 2.0   # 0.029823
        large_height   = 0.750036
    
        small_diameter = large_diameter / 2.0   # 0.029823
        small_radius   = small_diameter / 2.0   # 0.0149115
        small_height   = large_height * 5.0     # 3.75018
    
        print(f"[Params] Large cyl: r={large_radius:.6f}, h={large_height:.6f}")
        print(f"[Params] Small cyl: r={small_radius:.6f}, h={small_height:.6f}")
    
        # --- Step 1: Large cylinder centered at origin ---
        # Spans Z: -large_height/2 to +large_height/2
        large_cyl = cq.Workplane("XY").cylinder(large_height, large_radius)
    
        # --- Debug: Step 1 ---
        bb1 = large_cyl.val().BoundingBox()
        vol1 = large_cyl.val().Volume()
        expected_vol1 = math.pi * large_radius**2 * large_height
        print(f"[Step 1 - Large Cyl] BBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Large Cyl] Expected dims: x={large_diameter:.6f}, y={large_diameter:.6f}, z={large_height:.6f}")
        print(f"[Step 1 - Large Cyl] Volume: {vol1:.8f}, Expected: {expected_vol1:.8f}")
        print(f"[Step 1 - Large Cyl] Faces: {large_cyl.faces().size()} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Large Cyl] Z range: [{bb1.zmin:.6f}, {bb1.zmax:.6f}]")
        print(f"[Step 1 - Large Cyl] {'PASS' if abs(bb1.zlen - large_height) < 1e-4 else 'MISMATCH: height wrong'}")
    
        # --- Step 2: Small cylinder at the bottom of the large cylinder ---
        # Bottom of large cylinder is at Z = -large_height/2
        # Small cylinder hangs below: top at Z = -large_height/2, bottom at Z = -large_height/2 - small_height
        # We create it centered at Z = -large_height/2 - small_height/2
        small_cyl_center_z = -large_height / 2.0 - small_height / 2.0
        print(f"[Step 2] Small cyl center Z: {small_cyl_center_z:.6f}")
        print(f"[Step 2] Small cyl Z range: [{small_cyl_center_z - small_height/2:.6f}, {small_cyl_center_z + small_height/2:.6f}]")
    
        small_cyl = (
            cq.Workplane("XY")
            .workplane(offset=small_cyl_center_z)
            .cylinder(small_height, small_radius)
        )
    
        # --- Debug: Step 2 ---
        bb2 = small_cyl.val().BoundingBox()
        vol2 = small_cyl.val().Volume()
        expected_vol2 = math.pi * small_radius**2 * small_height
        print(f"[Step 2 - Small Cyl] BBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Small Cyl] Expected dims: x={small_diameter:.6f}, y={small_diameter:.6f}, z={small_height:.6f}")
        print(f"[Step 2 - Small Cyl] Volume: {vol2:.8f}, Expected: {expected_vol2:.8f}")
        print(f"[Step 2 - Small Cyl] Z range: [{bb2.zmin:.6f}, {bb2.zmax:.6f}]")
        expected_zmin = -large_height / 2.0 - small_height
        expected_zmax = -large_height / 2.0
        print(f"[Step 2 - Small Cyl] Expected Z range: [{expected_zmin:.6f}, {expected_zmax:.6f}]")
        print(f"[Step 2 - Small Cyl] {'PASS' if abs(bb2.zmin - expected_zmin) < 1e-4 and abs(bb2.zmax - expected_zmax) < 1e-4 else 'MISMATCH: Z range wrong'}")
    
        # --- Step 3: Union the two cylinders ---
        result = large_cyl.union(small_cyl)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol1 + expected_vol2  # no overlap since they share only a face
        print(f"[Step 3 - Union] BBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Union] Z range: [{bb3.zmin:.6f}, {bb3.zmax:.6f}]")
        expected_total_zlen = large_height + small_height
        print(f"[Step 3 - Union] Expected total Z length: {expected_total_zlen:.6f}")
        print(f"[Step 3 - Union] Volume: {vol3:.8f}, Expected: {expected_vol3:.8f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 2)")
        print(f"[Step 3 - Union] {'PASS' if abs(bb3.zlen - expected_total_zlen) < 1e-4 else 'MISMATCH: total height wrong'}")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - large_diameter) < TOL, \
            f"X extent: expected {large_diameter:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - large_diameter) < TOL, \
            f"Y extent: expected {large_diameter:.6f}, got {bb.ylen:.6f}"
    
        expected_total_height = large_height + small_height
        assert abs(bb.zlen - expected_total_height) < TOL, \
            f"Total Z height: expected {expected_total_height:.6f}, got {bb.zlen:.6f}"
    
        # Z range: top of large cyl at +large_height/2, bottom of small cyl at -large_height/2 - small_height
        assert abs(bb.zmax - large_height / 2.0) < TOL, \
            f"Z max: expected {large_height/2.0:.6f}, got {bb.zmax:.6f}"
        assert abs(bb.zmin - (-large_height / 2.0 - small_height)) < TOL, \
            f"Z min: expected {-large_height/2.0 - small_height:.6f}, got {bb.zmin:.6f}"
    
        # Volume check
        vol = result.val().Volume()
        expected_vol = math.pi * large_radius**2 * large_height + math.pi * small_radius**2 * small_height
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.8f}, got {vol:.8f}"
    
        # Cylindrical faces: 2 (one for each cylinder's curved surface)
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 2, \
            f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # Planar faces: top of large cyl + bottom of small cyl + annular ring at junction = 3
        planar_faces = result.faces('%Plane').size()
        assert planar_faces == 3, \
            f"Planar faces: expected 3 (top, bottom, annular ring), got {planar_faces}"
    
        # Small cylinder diameter is half of large
        assert abs(small_diameter - large_diameter / 2.0) < TOL, \
            f"Small diameter ratio: expected {large_diameter/2.0:.6f}, got {small_diameter:.6f}"
    
        # Small cylinder height is 5x large cylinder height
        assert abs(small_height - large_height * 5.0) < TOL, \
            f"Small height ratio: expected {large_height*5.0:.6f}, got {small_height:.6f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00521217/gpt_generated.stl')
