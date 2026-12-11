import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (given) ---
        base = 0.037173
        height = 0.759401
        thickness = 0.015931
    
        # --- Parameters (chosen for "hollow" frame) ---
        wall = base * 0.25  # small relative to base to keep inner triangle valid
    
        # --- Step 1: Create outer and inner triangle wires on XY ---
        outer_wp = (
            cq.Workplane("XY")
            .moveTo(0.0, 0.0)
            .lineTo(base, 0.0)
            .lineTo(0.0, height)
            .close()
        )
        outer_wire = outer_wp.wire().val()
    
        inner_wp = (
            cq.Workplane("XY")
            .moveTo(wall, wall)
            .lineTo(base - wall, wall)
            .lineTo(wall, height - wall)
            .close()
        )
        inner_wire = inner_wp.wire().val()
    
        # --- Step 2: Make a planar face with an inner hole (hollow triangle) ---
        face = cq.Face.makeFromWires(outer_wire, [inner_wire])
    
        # --- Step 3: Extrude to thickness to form the 3D object ---
        result = cq.Workplane("XY").add(face).extrude(thickness)
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        TOL = 1e-6
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Bounding box extents
        assert abs(bb.xmin - 0.0) < 1e-5 and abs(bb.xmax - base) < 1e-5, (
            f"X extents: expected [0, {base}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin - 0.0) < 1e-5 and abs(bb.ymax - height) < 1e-5, (
            f"Y extents: expected [0, {height}], got [{bb.ymin}, {bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < 1e-5 and abs(bb.zmax - thickness) < 1e-5, (
            f"Z extents: expected [0, {thickness}], got [{bb.zmin}, {bb.zmax}]"
        )
    
        assert abs(bb.xlen - base) < 1e-5, f"Overall X (base): expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < 1e-5, f"Overall Y (height): expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < 1e-5, f"Overall Z (thickness): expected {thickness}, got {bb.zlen}"
    
        # Proportion requirement
        assert height > 2 * base, f"Proportion: expected height > 2*base; got height={height}, base={base}"
    
        # Volume check: (outer_area - inner_area) * thickness
        outer_area = 0.5 * base * height
        inner_base = base - 2 * wall
        inner_height = height - 2 * wall
        assert inner_base > 0 and inner_height > 0, (
            f"Inner triangle invalid: expected inner_base>0 and inner_height>0; "
            f"got inner_base={inner_base}, inner_height={inner_height}"
        )
        inner_area = 0.5 * inner_base * inner_height
        expected_vol = (outer_area - inner_area) * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # All faces should be planar for a straight extrusion of a polygon with a polygon hole
        plane_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert plane_faces == total_faces, f"Face types: expected all planar; planar={plane_faces}, total={total_faces}"
    
        # Z-center at mid-thickness
        c = solid.Center()
        assert abs(c.z - thickness / 2) < 1e-5, f"Center Z: expected {thickness/2}, got {c.z}"
    
        # Containment checks: point in void should be outside, point in frame should be inside
        test_pt_void = (wall + inner_base * 0.2, wall + inner_height * 0.2, thickness / 2)
        assert not solid.isInside(test_pt_void, tolerance=1e-8), (
            f"Void containment: expected point {test_pt_void} to be outside solid (in hollow), but it was inside"
        )
        test_pt_mat = (wall * 0.5, wall * 0.5, thickness / 2)
        assert solid.isInside(test_pt_mat, tolerance=1e-8), (
            f"Material containment: expected point {test_pt_mat} to be inside solid, but it was outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00980412/gpt_generated.stl')
