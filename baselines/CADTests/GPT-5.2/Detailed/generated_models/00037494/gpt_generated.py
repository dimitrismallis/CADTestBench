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
        outer_w = 0.23077
        outer_h = 0.23077  # square in X-Z
        length_y = 0.75
    
        pad = 0.023077
        inner_w = outer_w - 2 * pad
        inner_h = outer_h - 2 * pad
    
        # --- Step 1: Outer square on XZ plane, extrude along Y ---
        result = (
            cq.Workplane("XZ")
            .rect(outer_w, outer_h)
            .extrude(length_y)
        )
    
        # --- Step 2: Inner square cut to create the pipe void (cut full length) ---
        result = (
            result
            .faces("<Y").workplane(centerOption="CenterOfMass")
            .rect(inner_w, inner_h)
            .cutBlind(-length_y)
        )
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - outer_w) < TOL, f"X size: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.zlen - outer_h) < TOL, f"Z size: expected {outer_h}, got {bb.zlen}"
        assert abs(bb.ylen - length_y) < TOL, f"Y length: expected {length_y}, got {bb.ylen}"
    
        # Centering in X and Z
        assert abs((bb.xmin + bb.xmax) / 2) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax) / 2}"
        assert abs((bb.zmin + bb.zmax) / 2) < TOL, f"Z center: expected 0, got {(bb.zmin + bb.zmax) / 2}"
    
        # Y extents: accept either [-L,0] or [0,+L]
        y_ok = (abs(bb.ymin - 0.0) < TOL and abs(bb.ymax - length_y) < TOL) or \
               (abs(bb.ymin + length_y) < TOL and abs(bb.ymax - 0.0) < TOL)
        assert y_ok, f"Y extents: expected [0,{length_y}] or [{-length_y},0], got [{bb.ymin},{bb.ymax}]"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: outer prism minus inner prism
        expected_vol = (outer_w * outer_h - inner_w * inner_h) * length_y
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Face type checks: should be all planar faces, total 10
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 10, f"Planar face count: expected 10, got {plane_faces}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Robust hollowness checks using point containment sampling
        y0, y1 = bb.ymin, bb.ymax
        ys = [y0 + 0.1 * (y1 - y0), (y0 + y1) / 2, y0 + 0.9 * (y1 - y0)]
    
        # points safely away from boundaries
        eps = 1e-5
        wall_x = (inner_w / 2 + outer_w / 2) / 2
        wall_z = 0.0
        void_x, void_z = 0.0, 0.0
    
        for y in ys:
            assert not solid.isInside((void_x + eps, y, void_z + eps), tolerance=1e-7), (
                f"Void sampling: expected point {(void_x, y, void_z)} to be hollow, but it is inside solid"
            )
            assert solid.isInside((wall_x, y, wall_z + eps), tolerance=1e-7), (
                f"Wall sampling: expected point {(wall_x, y, wall_z)} to be inside solid, but it is not"
            )
    
        # Ensure the inner opening exists on both ends:
        # At each end plane, a point in the inner square region just inside the boundary should be void (not inside),
        # while a point near the outer boundary should be solid.
        inner_pt = (inner_w / 4, 0.0, inner_h / 4)          # within inner opening region in XZ
        solid_pt = (outer_w / 2 - pad / 2, 0.0, 0.0)        # within wall region in XZ
    
        for y_end in [y0 + eps, y1 - eps]:
            assert not solid.isInside((inner_pt[0], y_end, inner_pt[2]), tolerance=1e-7), (
                f"End opening: expected inner region to be open at y={y_end}, but it is inside solid"
            )
            assert solid.isInside((solid_pt[0], y_end, solid_pt[2]), tolerance=1e-7), (
                f"End wall: expected wall region to be solid at y={y_end}, but it is not"
            )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00037494/gpt_generated.stl')
