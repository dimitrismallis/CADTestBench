import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (chosen to satisfy "large, short cylinder" with relative hole sizing) ---
        cyl_d = 80.0
        cyl_h = 20.0  # short relative to diameter
    
        center_hole_d = cyl_d / 8.0  # 1/8 diameter of the cylinder
        small_hole_d = center_hole_d / 2.0  # "even smaller" (explicit choice)
    
        # Place small holes around the center in a triangular formation (120° apart)
        bolt_circle_r = center_hole_d  # radius for the triangular pattern (explicit choice)
    
        # --- Step 1: Main cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_h, cyl_d / 2.0)
    
        # --- Step 2: Central through-hole (through entire height) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(center_hole_d)
    
        # --- Step 3: Three smaller through-holes in a triangular pattern around center ---
        pts = [
            (bolt_circle_r, 0.0),
            (bolt_circle_r * math.cos(math.radians(120)), bolt_circle_r * math.sin(math.radians(120))),
            (bolt_circle_r * math.cos(math.radians(240)), bolt_circle_r * math.sin(math.radians(240))),
        ]
        result = (
            result.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(small_hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - cyl_d) < TOL, f"Overall X: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < TOL, f"Overall Y: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_h) < TOL, f"Overall Z: expected {cyl_h}, got {bb.zlen}"
    
        # Should be centered at origin
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        # Face topology checks:
        # Outer wall: 1 cylindrical face; 4 through-holes -> 4 cylindrical faces
        expected_cyl_faces = 1 + 4
        actual_cyl_faces = result.faces("%Cylinder").size()
        assert actual_cyl_faces == expected_cyl_faces, (
            f"Cylindrical faces: expected {expected_cyl_faces} (outer + 4 holes), got {actual_cyl_faces}"
        )
    
        # Top/bottom planar faces should be 2
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 2, f"Planar faces: expected 2 (top & bottom), got {planar_faces}"
    
        # Volume check against analytical expectation
        base_vol = math.pi * (cyl_d / 2.0) ** 2 * cyl_h
        center_hole_vol = math.pi * (center_hole_d / 2.0) ** 2 * cyl_h
        small_holes_vol = 3.0 * math.pi * (small_hole_d / 2.0) ** 2 * cyl_h
        expected_vol = base_vol - center_hole_vol - small_holes_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 5e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.6f})"
        )
    
        # Robust hole existence/placement checks using point containment:
        # - A point on the axis of each through-hole (at z=0) must be OUTSIDE the solid (void).
        # - A point just outside each hole radius must be INSIDE the solid (material).
        z0 = 0.0
        eps = 0.2  # small offset for probing
    
        # Central hole: axis point must be void
        assert not solid.isInside((0.0, 0.0, z0), tolerance=1e-6), (
            "Central hole void check: expected (0,0,0) to be in the through-hole (outside solid), "
            "but it was inside solid"
        )
        # Just outside central hole radius should be material
        r_mat_center = center_hole_d / 2.0 + eps
        assert solid.isInside((r_mat_center, 0.0, z0), tolerance=1e-6), (
            f"Central hole boundary check: expected point ({r_mat_center},0,0) to be material (inside solid), "
            "but it was outside (hole too large/misplaced)"
        )
    
        # Small holes checks
        for i, (x, y) in enumerate(pts):
            assert not solid.isInside((x, y, z0), tolerance=1e-6), (
                f"Small hole {i} void check: expected ({x:.3f},{y:.3f},0) to be in the hole (outside solid), "
                "but it was inside solid"
            )
            r_mat_small = small_hole_d / 2.0 + eps
            # probe radially outward from the hole center toward global +X direction (any direction works)
            assert solid.isInside((x + r_mat_small, y, z0), tolerance=1e-6), (
                f"Small hole {i} boundary check: expected point ({x + r_mat_small:.3f},{y:.3f},0) "
                "to be material (inside solid), but it was outside"
            )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997300/gpt_generated.stl')
