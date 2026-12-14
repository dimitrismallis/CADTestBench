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
        # --- Parameters (units as given) ---
        base_x = 0.307377
        base_z = 0.307377
        base_y = 0.012295
    
        body_x = 0.307377
        body_z = 0.184426
        body_y = 0.737705
    
        # --- Step 1: Square base on XZ plane, extruded along Y and aligned to start at y=0 ---
        base = cq.Workplane("XZ").rect(base_x, base_z).extrude(base_y).translate((0, base_y, 0))
    
        # --- Step 2: Main body, extruded along Y and aligned to start at y=0 ---
        body = cq.Workplane("XZ").rect(body_x, body_z).extrude(body_y).translate((0, body_y, 0))
    
        # Fuse into a single solid
        result = base.union(body)
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents
        assert abs(bb.xlen - base_x) < TOL, f"Overall X length: expected {base_x}, got {bb.xlen}"
        assert abs(bb.zlen - base_z) < TOL, f"Overall Z length: expected {base_z}, got {bb.zlen}"
        assert abs(bb.ylen - body_y) < TOL, f"Overall Y length: expected {body_y}, got {bb.ylen}"
    
        # Expected placement: y from 0 .. body_y, centered in X and Z
        assert abs(bb.ymin - 0.0) < TOL, f"BB ymin: expected 0, got {bb.ymin}"
        assert abs(bb.ymax - body_y) < TOL, f"BB ymax: expected {body_y}, got {bb.ymax}"
        assert abs((bb.xmin + bb.xmax) * 0.5 - 0.0) < TOL, f"BB center X: expected 0, got {(bb.xmin + bb.xmax)*0.5}"
        assert abs((bb.zmin + bb.zmax) * 0.5 - 0.0) < TOL, f"BB center Z: expected 0, got {(bb.zmin + bb.zmax)*0.5}"
    
        # Single fused solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume: union of two prisms with overlap for y in [0, base_y] over the body cross-section
        expected_vol = (base_x * base_z * base_y) + (body_x * body_z * body_y) - (body_x * body_z * base_y)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-9, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # All planar faces; no cylinders expected
        plane_faces = result.faces("%Plane").size()
        all_faces = result.faces().size()
        assert plane_faces == all_faces, f"Face types: expected all planar faces, got planar={plane_faces}, total={all_faces}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Verify the extreme-Y faces exist and have expected areas
        bottom_faces = result.faces("<Y")
        top_faces = result.faces(">Y")
        assert bottom_faces.size() == 1, f"Bottom extreme face count (<Y): expected 1, got {bottom_faces.size()}"
        assert top_faces.size() == 1, f"Top extreme face count (>Y): expected 1, got {top_faces.size()}"
    
        bottom_area = bottom_faces.val().Area()
        top_area = top_faces.val().Area()
        expected_bottom_area = base_x * base_z
        expected_top_area = body_x * body_z
        assert abs(bottom_area - expected_bottom_area) < 1e-9, (
            f"Bottom face area: expected {expected_bottom_area}, got {bottom_area}"
        )
        assert abs(top_area - expected_top_area) < 1e-9, (
            f"Top face area: expected {expected_top_area}, got {top_area}"
        )
    
        # Containment sanity checks
        assert solid.isInside((0.0, body_y * 0.9, 0.0), tolerance=1e-9), "Containment: expected point inside main body"
        assert not solid.isInside((0.0, base_y * 0.5, base_z), tolerance=1e-9), "Containment: expected point outside (beyond base Z extent)"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00522404/gpt_generated.stl')
