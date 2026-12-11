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
        outer_r = 20.0
        outer_h = 8.0
    
        inner_r = 8.0
        inner_h = 6.0  # additional height above outer top
    
        # notch: a small rectangular cut on the right (+X) side of the inner cylinder
        notch_w = 6.0   # X direction width
        notch_d = 5.0   # Y direction depth
        notch_h = outer_h  # cut through the outer cylinder height only
        notch_gap = 1.0  # gap from inner cylinder OD to start of notch
    
        # Derived
        inner_od = 2 * inner_r
        # notch center x position (to the right of inner cylinder)
        notch_center_x = inner_r + notch_gap + notch_w / 2.0
    
        # --- Step 1: Create the first (outer) cylinder and extrude it ---
        result = cq.Workplane("XY").circle(outer_r).extrude(outer_h)
    
        # --- Step 2: Create a second cylinder in the middle of the first and extrude it (additive) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(inner_r)
            .extrude(inner_h)  # adds a boss on top
        )
    
        # --- Step 3: Cut off a small rectangle in the first cylinder, on the right side of the second cylinder ---
        # Place rectangle on the top face of the outer cylinder and cut down only through outer_h
        result = (
            result
            .faces(">Z[-2]").workplane(centerOption="CenterOfMass")  # top face of the outer cylinder (below boss top)
            .center(notch_center_x, 0)
            .rect(notch_w, notch_d)
            .cutBlind(-notch_h)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents:
        # X/Y should still be governed by the outer cylinder diameter.
        assert abs(bb.xlen - 2 * outer_r) < TOL, f"Overall X: expected {2*outer_r}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_r) < TOL, f"Overall Y: expected {2*outer_r}, got {bb.ylen}"
        # Z should include both heights (outer + inner boss)
        assert abs(bb.zlen - (outer_h + inner_h)) < TOL, f"Overall Z: expected {outer_h+inner_h}, got {bb.zlen}"
        # Base should start at Z=0 (extrude from XY plane)
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - (outer_h + inner_h)) < TOL, f"Z max: expected {outer_h+inner_h}, got {bb.zmax}"
    
        # Volume check (analytical):
        outer_vol = math.pi * outer_r**2 * outer_h
        inner_vol = math.pi * inner_r**2 * inner_h
        # notch volume is full rectangular prism only where it intersects the outer cylinder.
        # We intentionally position it fully within the outer cylinder radial boundary.
        notch_vol = notch_w * notch_d * notch_h
        expected_vol = outer_vol + inner_vol - notch_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
        )
    
        # Topology sanity:
        # Expect two main cylindrical side faces (outer cylinder and inner boss) plus one cylindrical face for the inner wall
        # (No hole, so generally 2 cylindrical faces; notch introduces planar faces only)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # Planar faces: bottom, top of boss, annular top of outer (with notch removed), plus notch faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 6, f"Planar faces: expected at least 6, got {plane_faces}"
    
        # Notch placement checks using isInside:
        # A point at the notch center within outer cylinder height should be removed (outside solid).
        test_z = outer_h / 2.0
        notch_pt = (notch_center_x, 0.0, test_z)
        assert not solid.isInside(notch_pt, tolerance=1e-6), f"Notch point should be outside solid, but is inside: {notch_pt}"
    
        # A nearby point just to the left of the notch (still outside inner cylinder) should remain inside.
        keep_pt = (inner_r + notch_gap / 2.0, 0.0, test_z)
        assert solid.isInside(keep_pt, tolerance=1e-6), f"Material point should be inside solid, but is outside: {keep_pt}"
    
        # Symmetry in Y (notch centered at y=0, so COM y should remain ~0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0, got {com.y}"
    
        # Notch breaks X symmetry; COM x should be slightly negative (material removed on +X side)
        assert com.x < 0, f"Center of mass X: expected < 0 due to notch on +X, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520671/gpt_generated.stl')
