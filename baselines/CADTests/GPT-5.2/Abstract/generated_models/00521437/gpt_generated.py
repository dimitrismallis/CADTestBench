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
        # --- Parameters (mm) ---
        L = 120.0  # base length in X
        W = 10.0   # base width in Y  (L/W = 12 -> within 10-15x)
        T = 3.0    # extrusion thickness (slight)
    
        # Two rectangular holes (cut through)
        hole_L = 50.0   # slightly less than half of base length (L/2 = 60)
        hole_W = 4.0    # slightly less than half of base width  (W/2 = 5)
    
        gap = 10.0      # clear gap between holes (in X)
        margin_y = 2.0  # ensures holes don't touch Y edges (since hole_W=4 -> leaves 3mm total, 1.5mm each side if centered)
    
        # Derived placement for symmetric hole centers
        x_center = gap / 2.0 + hole_L / 2.0  # centers at +/- x_center
    
        # --- Step 1: Base plate: extruded rectangle ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Step 2: Two symmetric rectangular through-holes cut from the top face ---
        # Use pushPoints to create both rectangles, then cutThruAll to guarantee full cut.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(-x_center, 0.0), (x_center, 0.0)])
            .rect(hole_L, hole_W)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z length: expected {T}, got {bb.zlen}"
    
        # The holes are centered, so overall part should remain centered at origin
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
        assert abs(com.z - (T / 2.0)) < TOL, f"Center of mass Z: expected ~{T/2.0}, got {com.z}"
    
        # Volume check: base - 2 * (hole_L * hole_W * T)
        expected_vol = (L * W * T) - 2.0 * (hole_L * hole_W * T)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face topology checks:
        # For a rectangular plate with two rectangular through-holes:
        # - 2 large outer faces (top+bottom)
        # - 4 outer side faces
        # - 2 holes * 4 interior side faces = 8
        # Total faces expected: 2 + 4 + 8 = 14 (all planar)
        total_faces = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert total_faces == 14, f"Face count: expected 14, got {total_faces}"
        assert planar_faces == 14, f"Planar face count: expected 14, got {planar_faces}"
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Containment checks to ensure holes exist and margins remain solid.
        # Points in the middle of each hole should be void; points in the plate margins should be solid.
        # Use points slightly away from faces to avoid tolerance ambiguity.
        z_mid = T / 2.0
    
        # Inside hole regions (should be outside the solid)
        assert not solid.isInside((x_center, 0.0, z_mid), tolerance=1e-6), (
            f"Hole void check (+X): expected point inside hole to be outside solid at ({x_center},0,{z_mid})"
        )
        assert not solid.isInside((-x_center, 0.0, z_mid), tolerance=1e-6), (
            f"Hole void check (-X): expected point inside hole to be outside solid at ({-x_center},0,{z_mid})"
        )
    
        # Between holes (gap region) should be solid
        assert solid.isInside((0.0, 0.0, z_mid), tolerance=1e-6), (
            "Gap solid check: expected center point (0,0,z_mid) to be inside solid"
        )
    
        # Near outer edges should be solid (confirm margins to X and Y edges)
        assert solid.isInside((bb.xmax - 1.0, 0.0, z_mid), tolerance=1e-6), (
            f"Outer margin solid check (+X): expected point to be inside solid at (xmax-1,0,{z_mid})"
        )
        assert solid.isInside((0.0, (W/2.0) - 0.2, z_mid), tolerance=1e-6), (
            f"Outer margin solid check (+Y): expected point to be inside solid near +Y edge"
        )
        assert solid.isInside((0.0, -(W/2.0) + 0.2, z_mid), tolerance=1e-6), (
            f"Outer margin solid check (-Y): expected point to be inside solid near -Y edge"
        )
    
        # Ensure holes don't touch Y edges: test just outside the hole's Y extent at hole center X is solid
        # Hole half-width = hole_W/2; test at y = hole_W/2 + small margin (but still within plate)
        y_just_outside_hole = (hole_W / 2.0) + 0.2
        assert y_just_outside_hole < (W / 2.0) - 0.01, "Test point setup invalid: y_just_outside_hole too close to outer edge"
        assert solid.isInside((x_center, y_just_outside_hole, z_mid), tolerance=1e-6), (
            "Y-margin check: expected point just outside hole in +Y direction to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00521437/gpt_generated.stl')
