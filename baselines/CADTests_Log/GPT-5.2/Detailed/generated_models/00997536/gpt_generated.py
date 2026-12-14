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
        # Parameters (units as provided)
        outer_d = 0.988192
        height = 0.75
    
        oct_sides = 8
        oct_d = 0.79436  # interpreted as "across flats" for the regular octagon
    
        outer_r = outer_d / 2.0
    
        # Convert across-flats diameter to circumradius for polygon()
        # across-flats = 2 * R * cos(pi/n)  =>  R = (across_flats/2)/cos(pi/n)
        oct_R = (oct_d / 2.0) / math.cos(math.pi / oct_sides)
    
        TOL = 1e-3
    
        # --- Step 1: Outer cylinder (circle sketch -> extrude) ---
        result = cq.Workplane("XY").circle(outer_r).extrude(height)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = math.pi * (outer_r ** 2) * height
        print("[Step 1 - Outer cylinder] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"Expected approx: ({outer_d:.6f}, {outer_d:.6f}, {height:.6f})")
        print(f"[Step 1 - Outer cylinder] Volume: {vol1:.9f} Expected: {expected_vol1:.9f}")
        print(f"[Step 1 - Outer cylinder] Faces: {result.faces().size()} (expected: 3 for a simple cylinder)")
        print(f"[Step 1 - Outer cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        print("[Step 1 - Outer cylinder] " +
              ("PASS" if (abs(bb1.xlen - outer_d) < 5*TOL and abs(bb1.ylen - outer_d) < 5*TOL and abs(bb1.zlen - height) < 5*TOL)
               else "MISMATCH: cylinder dimensions off"))
    
        # --- Step 2: Octagonal through-hole (polygon sketch -> cut thru all) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polygon(oct_sides, 2.0 * oct_R)  # polygon uses circumscribed diameter = 2R
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
    
        # Expected volume: outer cylinder - octagonal prism
        oct_area = (oct_sides / 2.0) * (oct_R ** 2) * math.sin(2.0 * math.pi / oct_sides)
        expected_vol2 = expected_vol1 - oct_area * height
    
        print("[Step 2 - Oct hole cut] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) "
              f"Expected approx unchanged: ({outer_d:.6f}, {outer_d:.6f}, {height:.6f})")
        print(f"[Step 2 - Oct hole cut] Volume: {vol2:.9f} Expected: {expected_vol2:.9f}")
        print(f"[Step 2 - Oct hole cut] Total faces: {result.faces().size()} (expected: 3 + 8 = 11 faces for through octagonal cut)")
        print(f"[Step 2 - Oct hole cut] Planar faces: {result.faces('%Plane').size()} (expected: 2 outer caps + 8 inner sides = 10 planar faces)")
        print(f"[Step 2 - Oct hole cut] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1 outer curved face)")
        print("[Step 2 - Oct hole cut] " +
              ("PASS" if (abs(bb2.xlen - outer_d) < 5*TOL and abs(bb2.ylen - outer_d) < 5*TOL and abs(bb2.zlen - height) < 5*TOL)
               else "MISMATCH: overall dimensions changed unexpectedly"))
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Bounding box checks
        assert abs(bb.xlen - outer_d) < 5*TOL, f"Overall X size: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < 5*TOL, f"Overall Y size: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < 5*TOL, f"Overall Z size: expected {height}, got {bb.zlen}"
    
        # Face type checks: 1 cylindrical outer face; all other faces planar
        cyl_faces = final.faces("%Cylinder").size()
        plane_faces = final.faces("%Plane").size()
        total_faces = final.faces().size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (outer surface), got {cyl_faces}"
        assert total_faces == 11, f"Total faces: expected 11 (3 original + 8 from oct hole), got {total_faces}"
        assert plane_faces == 10, f"Planar faces: expected 10 (2 caps + 8 inner sides), got {plane_faces}"
    
        # Specifically confirm 8 vertical planar faces for the octagonal hole walls
        vertical_planes = final.faces("%Plane").faces("#Z").size()
        assert vertical_planes == 8, f"Vertical planar faces: expected 8 (oct hole walls), got {vertical_planes}"
    
        # Volume check (allow small tolerance due to kernel/boolean nuances at small scale)
        expected_vol1 = math.pi * (outer_r ** 2) * height
        oct_area = (oct_sides / 2.0) * (oct_R ** 2) * math.sin(2.0 * math.pi / oct_sides)
        expected_vol2 = expected_vol1 - oct_area * height
        rel_err = abs(vol - expected_vol2) / expected_vol2 if expected_vol2 != 0 else abs(vol - expected_vol2)
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol2}, got {vol} (rel err {rel_err:.4f})"
    
        # Centering checks: overall solid should be centered in X/Y (outer cylinder centered at origin)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0, got {com.y}"
        assert abs(com.z - height/2.0) < 1e-6, f"Center of mass Z: expected {height/2.0}, got {com.z}"
    
        # Through-hole confirmation using point containment: points on centerline should be in the void (not inside solid)
        # (Pick points away from faces to avoid tolerance issues.)
        z_samples = [0.1 * height, 0.5 * height, 0.9 * height]
        for z in z_samples:
            inside = solid.isInside((0.0, 0.0, z), tolerance=1e-7)
            assert inside is False, f"Through-hole check: expected center point (0,0,{z}) to be in void, isInside returned {inside}"
    
        return final
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997536/gpt_generated.stl')
