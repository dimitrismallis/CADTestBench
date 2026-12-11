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
        base_len = 200.0      # "long" triangle base length along X
        height = 60.0         # triangle height along Y
        thickness = 10.0      # extrusion thickness along Z
    
        # --- Step 1: Create 2D isosceles triangle profile on XY plane ---
        # Place base endpoints at (-base_len/2, 0) and (base_len/2, 0)
        # Place apex at (0, height) so the two equal sides are symmetric about x=0
        tri = (
            cq.Workplane("XY")
            .moveTo(-base_len/2, 0)
            .lineTo(base_len/2, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Step 2: Extrude the triangle to make a prism ---
        result = tri.extrude(thickness)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - base_len) < TOL, f"Overall X length: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Overall Y length: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z length: expected {thickness}, got {bb.zlen}"
    
        # Placement checks: base centered on X, base on y=0, extrude from z=0 to z=thickness
        assert abs(bb.xmin + base_len/2) < TOL and abs(bb.xmax - base_len/2) < TOL, \
            f"X extents: expected [{-base_len/2}, {base_len/2}], got [{bb.xmin}, {bb.xmax}]"
        assert abs(bb.ymin - 0.0) < TOL and abs(bb.ymax - height) < TOL, \
            f"Y extents: expected [0, {height}], got [{bb.ymin}, {bb.ymax}]"
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - thickness) < TOL, \
            f"Z extents: expected [0, {thickness}], got [{bb.zmin}, {bb.zmax}]"
    
        # Volume check: area(triangle) * thickness
        tri_area = 0.5 * base_len * height
        expected_vol = tri_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, \
            f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Topology: triangular prism should have 5 faces (2 triangles + 3 rectangles)
        face_count = result.faces().size()
        assert face_count == 5, f"Face count: expected 5, got {face_count}"
    
        # Exactly 2 faces parallel to XY plane (top and bottom triangles)
        z_parallel_faces = result.faces("|Z").size()
        assert z_parallel_faces == 2, f"Faces parallel to XY (|Z): expected 2, got {z_parallel_faces}"
    
        # Center of mass should lie on symmetry plane x=0 for an isosceles triangle prism
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"Center of mass X: expected 0 (symmetry), got {com.x}"
    
        # Basic inside/outside sanity: a point near center should be inside, above should be outside
        assert solid.isInside((0, height/3, thickness/2), tolerance=1e-6), \
            "Containment: expected point inside solid, but it was outside"
        assert not solid.isInside((0, height/3, thickness + 1.0), tolerance=1e-6), \
            "Containment: expected point above solid to be outside, but it was inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520453/gpt_generated.stl')
