import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        side = 90.0                # equilateral triangle side length
        thickness = 12.0           # extrusion height (Z)
        semi_d = (2.0 / 3.0) * side
        semi_r = semi_d / 2.0
        tri_h = (math.sqrt(3) / 2.0) * side
    
        # Vertices for a downward-pointing equilateral triangle
        v_bottom = (0.0, -2.0 * tri_h / 3.0)
        v_left = (-side / 2.0, tri_h / 3.0)
        v_right = (side / 2.0, tri_h / 3.0)
        yb = v_bottom[1]
    
        def triangle_profile() -> cq.Workplane:
            """Return a fresh workplane with the triangle as pending wire."""
            return (
                cq.Workplane("XY")
                .moveTo(*v_bottom)
                .lineTo(*v_left)
                .lineTo(*v_right)
                .close()
            )
    
        # --- Step 1: Sketch triangle (implicit in helper) ---
        # --- Step 2: Extrude triangle to 3D ---
        base = triangle_profile().extrude(thickness)
    
        # --- Step 3: Build semicircular cutout tool and cut it out ---
        full_cyl = (
            cq.Workplane("XY")
            .center(v_bottom[0], v_bottom[1])
            .circle(semi_r)
            .extrude(thickness)
        )
    
        # Half-space Y <= yb represented by an extruded large rectangle whose top edge is at yb
        half_space = (
            cq.Workplane("XY")
            .center(0.0, yb - 1000.0)
            .rect(4000.0, 2000.0, centered=True)
            .extrude(thickness)
        )
    
        semi_tool = full_cyl.intersect(half_space)
    
        result = base.cut(semi_tool)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        s = result.val()
        bb = s.BoundingBox()
    
        # Overall extents should remain those of the original triangle prism
        expected_ymin = -2.0 * tri_h / 3.0
        expected_ymax = tri_h / 3.0
    
        assert abs(bb.zlen - thickness) < TOL, f"Z thickness: expected {thickness}, got {bb.zlen}"
        assert abs(bb.xlen - side) < TOL, f"X overall: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - tri_h) < TOL, f"Y overall: expected {tri_h}, got {bb.ylen}"
    
        assert abs(bb.xmin + side / 2.0) < TOL and abs(bb.xmax - side / 2.0) < TOL, (
            f"X extents: expected [{-side/2.0}, {side/2.0}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin - expected_ymin) < TOL and abs(bb.ymax - expected_ymax) < TOL, (
            f"Y extents: expected [{expected_ymin}, {expected_ymax}], got [{bb.ymin}, {bb.ymax}]"
        )
    
        # Volume check against independently built expected solid (fresh triangle profile)
        expected_solid = triangle_profile().extrude(thickness).cut(semi_tool)
        expected_vol = expected_solid.val().Volume()
        actual_vol = s.Volume()
        assert abs(actual_vol - expected_vol) / max(expected_vol, 1e-9) < 1e-6, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Semicylinder wall should introduce at least one cylindrical face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1 from semicyl cut, got {cyl_faces}"
    
        # Top & bottom faces exist (planar)
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Point containment sanity:
        inside_pt = (0.0, 0.0, thickness / 2.0)
        assert s.isInside(inside_pt, tolerance=1e-6), f"isInside: expected point {inside_pt} inside solid"
    
        # Point in the removed semicircle "bite" should be outside
        outside_pt = (0.0, yb + 0.2 * semi_r, thickness / 2.0)
        assert not s.isInside(outside_pt, tolerance=1e-6), (
            f"isInside: expected point {outside_pt} outside due to semicircle cut"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00998714/gpt_generated.stl')
