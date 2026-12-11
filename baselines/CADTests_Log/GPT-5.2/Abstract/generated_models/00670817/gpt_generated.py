import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_radius = 20.0
        thickness = 4.0              # "small amount"
        inner_radius = outer_radius / 2.0
        TOL = 1e-3
    
        # --- Step 1: Base disk (circle extruded) ---
        result = cq.Workplane("XY").circle(outer_radius).extrude(thickness)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * outer_radius**2 * thickness
        print("[Step 1 - Base disk] BoundingBox "
              f"x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f} "
              f"(expected: {2*outer_radius:.3f}, {2*outer_radius:.3f}, {thickness:.3f})")
        print(f"[Step 1 - Base disk] Volume={s1.Volume():.3f} (expected: {expected_vol1:.3f})")
        print(f"[Step 1 - Base disk] Faces={result.faces().size()} (expected: 3 for a cylinder)")
        print(f"[Step 1 - Base disk] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 1)")
        pass_dim1 = (abs(bb1.xlen - 2*outer_radius) < 1e-2 and
                     abs(bb1.ylen - 2*outer_radius) < 1e-2 and
                     abs(bb1.zlen - thickness) < 1e-2)
        print(f"[Step 1 - Base disk] {'PASS' if pass_dim1 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Central through-hole (radius = half of original circle) ---
        # Use a workplane on the top face and cut through all.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(2 * inner_radius)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = math.pi * (outer_radius**2 - inner_radius**2) * thickness
        print("[Step 2 - Center hole] BoundingBox "
              f"x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f} "
              f"(expected unchanged: {2*outer_radius:.3f}, {2*outer_radius:.3f}, {thickness:.3f})")
        print(f"[Step 2 - Center hole] Volume={s2.Volume():.3f} (expected: {expected_vol2:.3f})")
        print(f"[Step 2 - Center hole] Faces={result.faces().size()} (expected: 4 for a washer)")
        print(f"[Step 2 - Center hole] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 2: outer + inner)")
        pass_cyl2 = (result.faces("%Cylinder").size() == 2)
        print(f"[Step 2 - Center hole] {'PASS' if pass_cyl2 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - 2 * outer_radius) < TOL, f"X size: expected {2*outer_radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_radius) < TOL, f"Y size: expected {2*outer_radius}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z size: expected {thickness}, got {bb.zlen}"
    
        # Hole check via cylindrical faces (outer wall + inner hole wall)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # Volume check (disk minus hole)
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * thickness
        actual_vol = final.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel_err={rel_err})"
    
        # Centering / symmetry sanity checks: center of mass should be at x=y=0, z=thickness/2
        com = cq.Shape.centerOfMass(final)
        assert abs(com.x) < 1e-6, f"COM x: expected 0, got {com.x}"
        assert abs(com.y) < 1e-6, f"COM y: expected 0, got {com.y}"
        assert abs(com.z - thickness / 2.0) < 1e-6, f"COM z: expected {thickness/2.0}, got {com.z}"
    
        # Simple inside/outside checks (point in hole should be outside; point in ring should be inside)
        assert not final.isInside((0, 0, thickness / 2.0), tolerance=1e-6), \
            "Point at center should be in the hole (outside solid), but isInside returned True"
        assert final.isInside((0.75 * outer_radius, 0, thickness / 2.0), tolerance=1e-6), \
            "Point in the ring should be inside the solid, but isInside returned False"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670817/gpt_generated.stl')
