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
        square_side = 40.0          # side length of bottom square (in X and Z)
        base_thk_y = 6.0            # small extrusion along Y for the base
        pillar_z_width = square_side / 2.0   # around half the square width (in Z)
        pillar_height_y = 160.0     # very large extrusion along Y for the pillar
    
        # --- Step 1: Base "square footprint" oriented on XZ, extruded along +Y ---
        # Build as a box so Y runs from 0..base_thk_y deterministically.
        base = cq.Workplane("XY").box(
            square_side, base_thk_y, square_side,
            centered=(True, False, True)  # X centered, Y starts at 0, Z centered
        )
    
        # --- Step 2: Pillar on top: same X length as square, ~half the Z width, tall in +Y ---
        result = (
            base
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .rect(square_side, pillar_z_width)
            .extrude(pillar_height_y)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - square_side) < TOL, f"Overall X length: expected {square_side}, got {bb.xlen}"
        assert abs(bb.zlen - square_side) < TOL, f"Overall Z length: expected {square_side}, got {bb.zlen}"
        assert abs(bb.ylen - (base_thk_y + pillar_height_y)) < TOL, (
            f"Overall Y length: expected {base_thk_y + pillar_height_y}, got {bb.ylen}"
        )
    
        # Placement/centering
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, (
            f"Centered in X: expected center 0, got {(bb.xmin + bb.xmax)/2.0}"
        )
        assert abs((bb.zmin + bb.zmax) / 2.0) < TOL, (
            f"Centered in Z: expected center 0, got {(bb.zmin + bb.zmax)/2.0}"
        )
        assert abs(bb.ymin - 0.0) < TOL, f"Y min: expected 0, got {bb.ymin}"
    
        # Volume = base + pillar (no overlap)
        base_vol = square_side * square_side * base_thk_y
        pillar_vol = square_side * pillar_z_width * pillar_height_y
        expected_vol = base_vol + pillar_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Topology/type checks
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        plane_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert plane_faces == total_faces, (
            f"All faces planar: expected planar==total, got planar {plane_faces} vs total {total_faces}"
        )
        # Face splitting on coplanar regions can legitimately increase face count.
        assert plane_faces >= 8, f"Planar face count: expected >=8, got {plane_faces}"
    
        # Feature-specific containment checks
        y_probe = base_thk_y + pillar_height_y * 0.5
        assert solid.isInside((0, y_probe, 0), tolerance=1e-6), (
            "Containment: expected point inside pillar at (0, y_probe, 0)"
        )
        assert not solid.isInside((0, y_probe, pillar_z_width / 2.0 + 1.0), tolerance=1e-6), (
            "Containment: expected point outside pillar beyond its Z half-width"
        )
    
        y_base_probe = base_thk_y * 0.5
        assert solid.isInside((0, y_base_probe, square_side / 2.0 - 1.0), tolerance=1e-6), (
            "Containment: expected point inside base near its Z edge"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00522404/gpt_generated.stl')
