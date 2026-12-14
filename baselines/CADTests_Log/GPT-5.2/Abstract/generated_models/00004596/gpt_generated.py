import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        outer_radius = 10.0
        inner_radius = 2.0   # "small inner radius"
        height = 120.0       # "long" cylinder
    
        TOL = 1e-2
    
        # --- Step 1: Create outer solid cylinder ---
        result = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * (outer_radius ** 2) * height
        print("[Step 1 - Outer cylinder]")
        print(f"  BoundingBox (x,y,z): ({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) "
              f"expected ({2*outer_radius:.3f}, {2*outer_radius:.3f}, {height:.3f})")
        print(f"  Volume: {s1.Volume():.3f} expected {expected_vol1:.3f}")
        print(f"  Faces total: {result.faces().size()} (expected 3 for a cylinder)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected 1)")
        ok1 = (
            abs(bb1.xlen - 2 * outer_radius) < TOL and
            abs(bb1.ylen - 2 * outer_radius) < TOL and
            abs(bb1.zlen - height) < TOL and
            abs(s1.Volume() - expected_vol1) / expected_vol1 < 1e-3
        )
        print(f"  {'PASS' if ok1 else 'MISMATCH: outer cylinder geometry off'}")
    
        # --- Step 2: Cut inner through-cylinder to make it hollow ---
        # Use hole() from top face to guarantee through cut aligned with Z axis.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(2 * inner_radius)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = math.pi * (outer_radius ** 2 - inner_radius ** 2) * height
        print("[Step 2 - Inner bore cut]")
        print(f"  BoundingBox (x,y,z): ({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) "
              f"expected unchanged ({2*outer_radius:.3f}, {2*outer_radius:.3f}, {height:.3f})")
        print(f"  Volume: {s2.Volume():.3f} expected {expected_vol2:.3f}")
        print(f"  Faces total: {result.faces().size()} (expected 4: 2 planar annuli + 2 cylinders)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected 2: OD+ID)")
        ok2 = (
            abs(bb2.xlen - 2 * outer_radius) < TOL and
            abs(bb2.ylen - 2 * outer_radius) < TOL and
            abs(bb2.zlen - height) < TOL and
            (abs(s2.Volume() - expected_vol2) / expected_vol2) < 0.01
        )
        print(f"  {'PASS' if ok2 else 'MISMATCH: hollowing cut / volume mismatch'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - 2 * outer_radius) < TOL, f"X size: expected {2*outer_radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_radius) < TOL, f"Y size: expected {2*outer_radius}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
    
        # Face type checks: should have 2 cylindrical faces (inner + outer)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (OD+ID), got {cyl_faces}"
    
        # Planar faces: top and bottom annulus faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 2, f"Planar faces: expected 2 (top+bottom), got {plane_faces}"
    
        # Volume check against analytic value
        expected_vol = math.pi * (outer_radius ** 2 - inner_radius ** 2) * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Centering/symmetry: center of mass should be near origin
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6 and abs(com.z) < 1e-6, (
            f"Center of mass expected at origin, got ({com.x}, {com.y}, {com.z})"
        )
    
        # Sanity: ensure the axis hole actually exists (point on axis should be outside solid)
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), (
            "Expected the cylinder axis to be hollow; point (0,0,0) should NOT be inside solid."
        )
        # And material point between inner and outer radii should be inside
        mid_r = (inner_radius + outer_radius) * 0.5
        assert solid.isInside((mid_r, 0, 0), tolerance=1e-6), (
            f"Expected material at r={mid_r}; point ({mid_r},0,0) should be inside."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00004596/gpt_generated.stl')
