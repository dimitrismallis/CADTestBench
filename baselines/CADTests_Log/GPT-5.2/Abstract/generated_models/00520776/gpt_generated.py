import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        outer_radius = 10.0
        height = 20.0
        hole_radius = 0.5  # very small hole
    
        TOL = 1e-2
    
        # --- Step 1: Outer circle + positive extrusion (outer cylinder) ---
        result = cq.Workplane("XY").circle(outer_radius).extrude(height)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * outer_radius**2 * height
        print("[Step 1 - Outer cylinder] BoundingBox (x,y,z): "
              f"{bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f} (expected: {2*outer_radius:.3f}, {2*outer_radius:.3f}, {height:.3f})")
        print(f"[Step 1 - Outer cylinder] Volume: {s1.Volume():.3f} (expected: {expected_vol1:.3f})")
        print(f"[Step 1 - Outer cylinder] Faces: {result.faces().size()} (expected: 3 for a cylinder)")
        cyl_faces1 = result.faces("%Cylinder").size()
        print(f"[Step 1 - Outer cylinder] Cylindrical faces: {cyl_faces1} (expected: 1)")
        ok1 = (
            abs(bb1.xlen - 2 * outer_radius) < TOL and
            abs(bb1.ylen - 2 * outer_radius) < TOL and
            abs(bb1.zlen - height) < TOL and
            abs(s1.Volume() - expected_vol1) / expected_vol1 < 1e-3 and
            cyl_faces1 == 1
        )
        print(f"[Step 1 - Outer cylinder] {'PASS' if ok1 else 'MISMATCH: size/volume/cyl-faces'}")
    
        # --- Step 2: Inner very-small circle + negative extrusion (cut hole) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = expected_vol1 - (math.pi * hole_radius**2 * height)
        print("[Step 2 - Cut small hole] BoundingBox (x,y,z): "
              f"{bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f} (expected unchanged: {2*outer_radius:.3f}, {2*outer_radius:.3f}, {height:.3f})")
        print(f"[Step 2 - Cut small hole] Volume: {s2.Volume():.3f} (expected: {expected_vol2:.3f})")
        print(f"[Step 2 - Cut small hole] Faces: {result.faces().size()} (expected: 4 for cylinder with through-hole)")
        cyl_faces2 = result.faces("%Cylinder").size()
        print(f"[Step 2 - Cut small hole] Cylindrical faces: {cyl_faces2} (expected: 2: outer + inner hole wall)")
        ok2 = (
            abs(bb2.xlen - 2 * outer_radius) < TOL and
            abs(bb2.ylen - 2 * outer_radius) < TOL and
            abs(bb2.zlen - height) < TOL and
            abs(s2.Volume() - expected_vol2) / expected_vol2 < 5e-3 and
            cyl_faces2 == 2
        )
        print(f"[Step 2 - Cut small hole] {'PASS' if ok2 else 'MISMATCH: hole/volume/cyl-faces'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions unchanged by hole
        assert abs(bb.xlen - 2 * outer_radius) < TOL, f"X size: expected {2*outer_radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_radius) < TOL, f"Y size: expected {2*outer_radius}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
    
        # Cylinder-with-hole topology checks
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2 (outer wall + hole wall), got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2 (top/bottom annulus), got {result.faces('%Plane').size()}"
        assert result.faces().size() == 4, \
            f"Total faces: expected 4 (2 planar + 2 cylindrical), got {result.faces().size()}"
    
        # Volume check vs analytic expectation
        expected_volume = math.pi * outer_radius**2 * height - math.pi * hole_radius**2 * height
        actual_volume = solid.Volume()
        rel_err = abs(actual_volume - expected_volume) / expected_volume
        assert rel_err < 5e-3, f"Volume: expected {expected_volume}, got {actual_volume} (rel err {rel_err})"
    
        # Robust hole existence checks using isInside:
        # - Point at centerline mid-height should be in the void (not inside solid)
        assert not solid.isInside((0, 0, height / 2), tolerance=1e-6), \
            "Hole check: expected point (0,0,h/2) to be in the hole (not inside solid), but isInside returned True"
    
        # - Point at radius midway between hole and outer wall should be inside the solid material
        material_r = (hole_radius + outer_radius) / 2.0
        assert solid.isInside((material_r, 0, height / 2), tolerance=1e-6), \
            f"Material check: expected point ({material_r},0,h/2) to be inside solid, but isInside returned False"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520776/gpt_generated.stl')
