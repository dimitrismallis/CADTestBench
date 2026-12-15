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
        inner_r = 15.0
        height = 40.0
        cut_angle_deg = 90.0  # sector to remove
    
        assert inner_r < outer_r
        assert 0.0 < cut_angle_deg < 360.0
    
        # --- Step 1: Create a hollow cylinder (tube) ---
        # Extrude from Z=0 to Z=height (default). Then cut inner bore thru all.
        tube = (
            cq.Workplane("XY")
            .circle(outer_r).extrude(height)
            .faces(">Z").workplane()
            .circle(inner_r).cutThruAll()
        )
    
        # --- Step 2: Cut out an angular sector from the tube ---
        # Wedge prism defined by a triangle (origin + two rays) extruded full height.
        half_ang = math.radians(cut_angle_deg / 2.0)
        r_big = outer_r + 5.0  # ensure it fully covers tube outer radius
    
        p1 = (0.0, 0.0)
        p2 = (r_big * math.cos(-half_ang), r_big * math.sin(-half_ang))
        p3 = (r_big * math.cos(half_ang), r_big * math.sin(half_ang))
    
        cutter = (
            cq.Workplane("XY")
            .polyline([p1, p2, p3]).close()
            .extrude(height)
        )
    
        result = tube.cut(cutter)
    
        # --- Final object verification ---
        TOL = 0.05
    
        solid = result.findSolid()
        bb = solid.BoundingBox()
    
        # Z should be from 0 to height
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
        assert abs(bb.zlen - height) < TOL, f"Z len: expected {height}, got {bb.zlen}"
    
        # X/Y extents should still reach +/- outer_r
        assert abs(bb.xmin + outer_r) < TOL, f"X min: expected {-outer_r}, got {bb.xmin}"
        assert abs(bb.xmax - outer_r) < TOL, f"X max: expected {outer_r}, got {bb.xmax}"
        assert abs(bb.ymin + outer_r) < TOL, f"Y min: expected {-outer_r}, got {bb.ymin}"
        assert abs(bb.ymax - outer_r) < TOL, f"Y max: expected {outer_r}, got {bb.ymax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: inner + outer
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
    
        # Planar faces: 2 end annulus faces + 2 radial cut faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 4, f"Planar faces: expected 4 (2 ends + 2 cut faces), got {plane_faces}"
    
        # Volume: remaining is (1 - cut_angle/360) of full tube volume
        tube_vol = math.pi * (outer_r**2 - inner_r**2) * height
        expected_vol = tube_vol * (1.0 - cut_angle_deg / 360.0)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Inside/outside checks at mid-height
        z_mid = height / 2.0
        r_test = (inner_r + outer_r) / 2.0
    
        # Removed sector near +X axis should be outside
        p_removed = (r_test, 0.0, z_mid)
        assert not solid.isInside(p_removed, tolerance=1e-6), (
            f"Removed sector point should be outside, but isInside returned True at {p_removed}"
        )
    
        # Kept sector near +Y axis should be inside
        p_kept = (0.0, r_test, z_mid)
        assert solid.isInside(p_kept, tolerance=1e-6), (
            f"Kept sector point should be inside, but isInside returned False at {p_kept}"
        )
    
        # Center of mass should shift away from +X direction (negative X)
        com = cq.Shape.centerOfMass(solid)
        assert com.x < -TOL, f"Center of mass X: expected negative shift, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00995686/gpt_generated.stl')
