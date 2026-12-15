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
        plate_len = 80.0   # X
        plate_wid = 50.0   # Y
        plate_thk = 6.0    # Z
    
        hole_d = 4.0
        hole_r = hole_d / 2.0
    
        # Slight offset from centerline, symmetric placement
        hole_x_offset = 15.0
        hole_y_offset = 0.0
    
        # --- Step 1: Sketch rectangle on XY and extrude to make plate ---
        result = cq.Workplane("XY").rect(plate_len, plate_wid).extrude(plate_thk)
    
        # --- Step 2: Cut two small symmetric circles (through-holes) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(hole_x_offset, hole_y_offset), (-hole_x_offset, hole_y_offset)])
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - plate_len) < TOL, f"Overall X length: expected {plate_len}, got {bb.xlen}"
        assert abs(bb.ylen - plate_wid) < TOL, f"Overall Y length: expected {plate_wid}, got {bb.ylen}"
        assert abs(bb.zlen - plate_thk) < TOL, f"Overall Z length: expected {plate_thk}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Faces: box has 6 planar faces; adding 2 through-holes adds 2 cylindrical faces
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert planar_faces == 6, f"Planar faces: expected 6, got {planar_faces}"
        assert cyl_faces == 2, f"Cylindrical faces (holes): expected 2, got {cyl_faces}"
    
        # Volume check (plate minus two through cylinders)
        plate_vol = plate_len * plate_wid * plate_thk
        hole_vol = 2.0 * math.pi * (hole_r ** 2) * plate_thk
        expected_vol = plate_vol - hole_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Symmetry: center of mass should remain centered in X/Y, and at mid-thickness in Z
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0 due to symmetry, got {com.y}"
        assert abs(com.z - plate_thk / 2.0) < 1e-6, (
            f"Center of mass Z: expected {plate_thk/2.0}, got {com.z}"
        )
    
        # Hole existence & location check via inside/outside sampling
        # At hole centerline, point should be void (not inside solid) for entire thickness.
        # Just outside the hole radius, point should be inside solid.
        z_test = plate_thk / 2.0
        eps_r = 0.25  # radial sampling margin
    
        for sx in (+hole_x_offset, -hole_x_offset):
            # Center of hole should be empty
            assert not solid.isInside((sx, hole_y_offset, z_test), tolerance=1e-6), (
                f"Hole void check: expected point at hole center (x={sx},y={hole_y_offset}) to be outside solid, "
                "but it is inside"
            )
    
            # A point slightly outside the hole radius should be solid
            px = sx + (hole_r + eps_r)
            assert solid.isInside((px, hole_y_offset, z_test), tolerance=1e-6), (
                f"Hole boundary check: expected point just outside hole (x={px},y={hole_y_offset}) to be inside solid, "
                "but it is outside"
            )
    
        # Ensure material exists at the plate center (no accidental slot connecting holes)
        assert solid.isInside((0, 0, z_test), tolerance=1e-6), (
            "Containment at center: expected solid material at (0,0,thk/2), but point is not inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00033093/gpt_generated.stl')
