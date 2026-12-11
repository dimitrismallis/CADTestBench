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
        w1, h1 = 60.0, 15.0   # base step width/height
        w2, h2 = 40.0, 12.0   # second step
        w3, h3 = 20.0, 10.0   # third step
        depth_y = 30.0        # extrusion depth along Y (as produced from XZ sketch)
    
        total_h = h1 + h2 + h3
    
        # --- Step 1: Create closed side profile on XZ plane (stepped polygon) ---
        x1, x2, x3 = w1 / 2.0, w2 / 2.0, w3 / 2.0
        z0 = 0.0
        z1 = h1
        z2 = h1 + h2
        z3 = total_h
    
        pts = [
            (-x1, z0),
            ( x1, z0),
            ( x1, z1),
            ( x2, z1),
            ( x2, z2),
            ( x3, z2),
            ( x3, z3),
            (-x3, z3),
            (-x3, z2),
            (-x2, z2),
            (-x2, z1),
            (-x1, z1),
        ]
    
        # --- Step 2: Extrude profile to create 3D pedestal ---
        # Note: For a sketch on the XZ plane, CadQuery extrudes along the plane normal (Y).
        # In practice this results in the solid spanning Y in [-depth_y, 0] for a positive distance.
        result = (
            cq.Workplane("XZ")
            .moveTo(*pts[0])
            .lineTo(*pts[1])
            .lineTo(*pts[2])
            .lineTo(*pts[3])
            .lineTo(*pts[4])
            .lineTo(*pts[5])
            .lineTo(*pts[6])
            .lineTo(*pts[7])
            .lineTo(*pts[8])
            .lineTo(*pts[9])
            .lineTo(*pts[10])
            .lineTo(*pts[11])
            .close()
            .extrude(depth_y)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - w1) < TOL, f"Overall X length: expected {w1}, got {bb.xlen}"
        assert abs(bb.ylen - depth_y) < TOL, f"Overall Y length: expected {depth_y}, got {bb.ylen}"
        assert abs(bb.zlen - total_h) < TOL, f"Overall Z height: expected {total_h}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
    
        # Y extents as produced by extrude from XZ plane
        assert abs(bb.ymin - (-depth_y)) < TOL, f"Y min: expected {-depth_y}, got {bb.ymin}"
        assert abs(bb.ymax - 0.0) < TOL, f"Y max: expected 0.0, got {bb.ymax}"
    
        # Solid count (should be a single solid)
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume check: volume = depth * area(side profile)
        profile_area = w1 * h1 + w2 * h2 + w3 * h3
        expected_vol = profile_area * depth_y
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face type/count checks (deterministic for this prismatic extrusion)
        n_profile_edges = len(pts)
        expected_faces = n_profile_edges + 2  # two end faces (at ymin/ymax) + one face per profile edge
        actual_faces = result.faces().size()
        assert actual_faces == expected_faces, f"Face count: expected {expected_faces}, got {actual_faces}"
        assert result.faces("%Plane").size() == expected_faces, (
            f"Planar face count: expected {expected_faces}, got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Center of mass checks:
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM X: expected ~0 due to symmetry, got {com.x}"
        assert abs(com.y - (-depth_y / 2.0)) < TOL, f"COM Y: expected {-depth_y/2.0}, got {com.y}"
        assert 0.0 < com.z < total_h, f"COM Z: expected between 0 and {total_h}, got {com.z}"
    
        # Step existence checks using point containment (use Y in middle of extrusion)
        ymid = -depth_y / 2.0
        assert solid.isInside((0.0, ymid, h1 * 0.5), tolerance=1e-6), (
            "Containment: expected inside base step at mid-height of h1"
        )
        assert solid.isInside((0.0, ymid, h1 + h2 * 0.5), tolerance=1e-6), (
            "Containment: expected inside second step at mid-height of h2"
        )
        assert solid.isInside((0.0, ymid, h1 + h2 + h3 * 0.5), tolerance=1e-6), (
            "Containment: expected inside third step at mid-height of h3"
        )
    
        # Points that should be outside because widths step inwards:
        assert not solid.isInside((x2 + 2.0, ymid, h1 + 1.0), tolerance=1e-6), (
            "Containment: expected outside (beyond w2/2) in the second-step Z band"
        )
        assert not solid.isInside((x3 + 2.0, ymid, z2 + 1.0), tolerance=1e-6), (
            "Containment: expected outside (beyond w3/2) in the third-step Z band"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00682075/gpt_generated.stl')
