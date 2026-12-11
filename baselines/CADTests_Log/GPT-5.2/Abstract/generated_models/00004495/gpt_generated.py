import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_d = 40.0
        inner_d = 24.0
        height = 30.0
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        TOL = 1e-2  # dimensional tolerance for bbox checks
    
        # --- Step 1: Create outer solid cylinder ---
        result = cq.Workplane("XY").cylinder(height, outer_r)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = math.pi * (outer_r ** 2) * height
        print("[Step 1 - Outer cylinder] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) expected "
              f"({outer_d:.2f}, {outer_d:.2f}, {height:.2f})")
        print(f"[Step 1 - Outer cylinder] Volume: {vol1:.2f} expected: {exp_vol1:.2f}")
        print(f"[Step 1 - Outer cylinder] Faces total: {result.faces().size()} expected: 3 (2 planes + 1 cylinder)")
        print(f"[Step 1 - Outer cylinder] Planar faces: {result.faces('%Plane').size()} expected: 2")
        print(f"[Step 1 - Outer cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} expected: 1")
        step1_pass = (
            abs(bb1.xlen - outer_d) < TOL and
            abs(bb1.ylen - outer_d) < TOL and
            abs(bb1.zlen - height) < TOL and
            abs(vol1 - exp_vol1) / exp_vol1 < 1e-3 and
            result.faces("%Plane").size() == 2 and
            result.faces("%Cylinder").size() == 1
        )
        print(f"[Step 1 - Outer cylinder] {'PASS' if step1_pass else 'MISMATCH: geometry not as expected'}")
    
        # --- Step 2: Cut inner cylinder (through) to make it hollow ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(inner_d)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        exp_vol2 = math.pi * (outer_r**2 - inner_r**2) * height
        print("[Step 2 - Inner cut / hollow] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected unchanged "
              f"({outer_d:.2f}, {outer_d:.2f}, {height:.2f})")
        print(f"[Step 2 - Inner cut / hollow] Volume: {vol2:.2f} expected: {exp_vol2:.2f}")
        print(f"[Step 2 - Inner cut / hollow] Faces total: {result.faces().size()} expected: 4 (2 planes + 2 cylinders)")
        print(f"[Step 2 - Inner cut / hollow] Planar faces: {result.faces('%Plane').size()} expected: 2")
        print(f"[Step 2 - Inner cut / hollow] Cylindrical faces: {result.faces('%Cylinder').size()} expected: 2")
        step2_pass = (
            abs(bb2.xlen - outer_d) < TOL and
            abs(bb2.ylen - outer_d) < TOL and
            abs(bb2.zlen - height) < TOL and
            abs(vol2 - exp_vol2) / exp_vol2 < 5e-3 and
            result.faces("%Plane").size() == 2 and
            result.faces("%Cylinder").size() == 2
        )
        print(f"[Step 2 - Inner cut / hollow] {'PASS' if step2_pass else 'MISMATCH: hollowing not as expected'}")
    
        # --- Step 3: Debug checks for hollow region using isInside() ---
        solid3 = result.val()
        # point in the void (should NOT be inside solid)
        p_void = (inner_r * 0.5, 0.0, 0.0)
        # point in the wall (should be inside solid)
        p_wall = ((inner_r + outer_r) * 0.5, 0.0, 0.0)
        # point outside (should NOT be inside solid)
        p_out = (outer_r + 1.0, 0.0, 0.0)
    
        inside_void = solid3.isInside(p_void, tolerance=1e-6)
        inside_wall = solid3.isInside(p_wall, tolerance=1e-6)
        inside_out = solid3.isInside(p_out, tolerance=1e-6)
    
        print(f"[Step 3 - Hollow validation] isInside(void point {p_void}): {inside_void} expected: False")
        print(f"[Step 3 - Hollow validation] isInside(wall point {p_wall}): {inside_wall} expected: True")
        print(f"[Step 3 - Hollow validation] isInside(outside point {p_out}): {inside_out} expected: False")
    
        # Radial line from inside void to outside should intersect cylindrical faces
        faces_hit_radial = solid3.facesIntersectedByLine((0.0, 0.0, 0.0), (1.0, 0.0, 0.0))
        print(f"[Step 3 - Hollow validation] facesIntersectedByLine radial (+X) hits: {len(faces_hit_radial)} expected: >= 2")
        print(f"[Step 3 - Hollow validation] {'PASS' if (not inside_void and inside_wall and not inside_out and len(faces_hit_radial) >= 2) else 'MISMATCH: hollow tests failed'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - outer_d) < TOL, f"X size: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Y size: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
    
        # Face type counts: simple hollow tube → 2 planar annulus faces + 2 cylindrical faces
        assert final.faces("%Plane").size() == 2, (
            f"Planar faces: expected 2 (top/bottom), got {final.faces('%Plane').size()}"
        )
        assert final.faces("%Cylinder").size() == 2, (
            f"Cylindrical faces: expected 2 (outer+inner), got {final.faces('%Cylinder').size()}"
        )
    
        # Volume check vs analytic tube volume
        expected_vol = math.pi * (outer_r**2 - inner_r**2) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Centering / symmetry: centered at origin in X/Y
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6, f"Center XY: expected near (0,0), got ({c.x}, {c.y})"
    
        # Hollow verification: point in void must not be inside solid; point in wall must be inside
        assert solid.isInside(p_void, tolerance=1e-6) is False, (
            f"Hollow check: expected void point {p_void} to be outside solid (False), got True"
        )
        assert solid.isInside(p_wall, tolerance=1e-6) is True, (
            f"Hollow check: expected wall point {p_wall} to be inside solid (True), got False"
        )
        assert solid.isInside(p_out, tolerance=1e-6) is False, (
            f"Outside check: expected outside point {p_out} to be outside solid (False), got True"
        )
    
        # Radial line should cross inner and outer cylindrical surfaces → at least 2 face intersections
        radial_hits = solid.facesIntersectedByLine((0.0, 0.0, 0.0), (1.0, 0.0, 0.0))
        assert len(radial_hits) >= 2, (
            f"Radial line intersection: expected >=2 face hits (inner/outer cylinders), got {len(radial_hits)}"
        )
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00004495/gpt_generated.stl')
