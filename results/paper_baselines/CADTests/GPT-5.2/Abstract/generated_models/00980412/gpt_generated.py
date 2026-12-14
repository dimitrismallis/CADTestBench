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
        base = 80.0               # along X
        height = 190.0            # along Y (more than twice base)
        wall = 6.0                # ring wall thickness
        thickness = 18.0          # extrusion height along Z
    
        # --- Step 1: Create outer right triangle on XY plane ---
        # Right angle at origin: (0,0), (base,0), (0,height)
        outer_pts = [(0, 0), (base, 0), (0, height)]
    
        # --- Step 2: Create inner triangle offset inward by constant wall thickness ---
        # For this axis-aligned right triangle, an inward offset is:
        # x >= wall, y >= wall, and x/base + y/height <= 1 - wall * sqrt(1/base^2 + 1/height^2)
        shrink = wall * math.sqrt(1.0 / (base * base) + 1.0 / (height * height))
        inner_pts = [(wall, wall), (base * (1 - shrink), wall), (wall, height * (1 - shrink))]
    
        # --- Step 3: Sketch as a hollow triangle (outer minus inner), then extrude ---
        result = (
            cq.Workplane("XY")
            .polyline(outer_pts).close()
            .polyline(inner_pts).close()
            .extrude(thickness)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xmin - 0.0) < TOL and abs(bb.ymin - 0.0) < TOL, (
            f"Origin corner: expected xmin=ymin=0, got xmin={bb.xmin:.3f}, ymin={bb.ymin:.3f}"
        )
        assert abs(bb.xlen - base) < TOL, f"X length: expected {base}, got {bb.xlen:.3f}"
        assert abs(bb.ylen - height) < TOL, f"Y length: expected {height}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - thickness) < TOL, f"Z length: expected {thickness}, got {bb.zlen:.3f}"
    
        # Volume check (area difference * thickness)
        outer_area = 0.5 * base * height
        inner_area = 0.5 * (base * (1 - shrink) - wall) * (height * (1 - shrink) - wall)
        expected_vol = (outer_area - inner_area) * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.1f}, got {actual_vol:.1f}"
        )
    
        # Topology / face-type sanity checks:
        # Two planar faces parallel to XY: top and bottom
        assert result.faces("|Z").size() == 2, (
            f"XY-parallel faces: expected 2 (top/bottom), got {result.faces('|Z').size()}"
        )
        # All faces are planar for a straight-extruded polygonal ring
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all faces planar, got planes={result.faces('%Plane').size()} total={result.faces().size()}"
        )
        # Expected total faces: 2 (top/bottom) + 6 side faces (3 outer + 3 inner) = 8
        assert result.faces().size() == 8, (
            f"Total faces: expected 8, got {result.faces().size()}"
        )
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Center of mass should be mid-thickness in Z since extrusion is symmetric about Z=0->thickness? (extrude is +Z from sketch plane)
        # CadQuery extrude from XY plane goes +Z, so COM.z should be thickness/2
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.z - thickness / 2.0) < TOL, (
            f"Center of mass Z: expected {thickness/2.0}, got {com.z:.3f}"
        )
    
        # Ensure the hollow exists: a point near the middle should be outside the solid,
        # while a point in the wall should be inside.
        # Pick a point safely inside the inner triangle region (roughly centroid of inner triangle)
        inner_centroid = (
            (inner_pts[0][0] + inner_pts[1][0] + inner_pts[2][0]) / 3.0,
            (inner_pts[0][1] + inner_pts[1][1] + inner_pts[2][1]) / 3.0,
            thickness / 2.0,
        )
        assert not solid.isInside(inner_centroid, tolerance=1e-6), (
            f"Hollow check: expected inner centroid point to be outside solid, but it is inside. Point={inner_centroid}"
        )
    
        wall_point = (wall / 2.0, wall / 2.0, thickness / 2.0)  # near the right-angle corner wall
        assert solid.isInside(wall_point, tolerance=1e-6), (
            f"Wall material check: expected point to be inside solid, but it is outside. Point={wall_point}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00980412/gpt_generated.stl')
