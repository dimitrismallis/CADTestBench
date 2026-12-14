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
        square_size = 100.0
        side_w = square_size / 5.0
        h = 20.0
        eps = 0.2
    
        # --- Step 1: Full footprint (square + left tab + right tab) as combined wires ---
        # Note: multiple rect() calls create multiple wires; combine() merges them into one profile
        footprint = (
            cq.Workplane("XY")
            .rect(square_size, square_size)
            .center(-square_size / 2.0 - side_w / 2.0, 0).rect(side_w, square_size)
            .center(square_size + side_w, 0).rect(side_w, square_size)
            .combine()
        )
    
        # Extrude 2h upward from z=0, then shift down by h to span [-h, +h]
        base = footprint.extrude(2 * h).translate((0, 0, -h))
    
        # --- Step 2: Cut away side-tab regions from the +Z half (z in [0..h]) ---
        side_wires = (
            cq.Workplane("XY")
            .center(-square_size / 2.0 - side_w / 2.0, 0).rect(side_w, square_size)
            .center(square_size + side_w, 0).rect(side_w, square_size)
            .combine()
        )
    
        # Build cut solid spanning [-eps/2 .. h+eps/2] in Z
        side_cut = side_wires.extrude(h + eps).translate((0, 0, -eps / 2.0))
        base = base.cut(side_cut)
    
        # --- Step 3: Cut away center square from the -Z half (z in [-h..0]) ---
        center_wire = cq.Workplane("XY").rect(square_size, square_size)
        # Build cut solid spanning [-(h+eps) .. 0] in Z
        center_cut = center_wire.extrude(h + eps).translate((0, 0, -(h + eps)))
        base = base.cut(center_cut)
    
        result = base
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.findSolid()
        bb = solid.BoundingBox()
    
        expected_x = square_size + 2 * side_w
        expected_y = square_size
        expected_z = 2 * h
    
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        assert abs(bb.xlen - expected_x) < TOL, f"BB xlen: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"BB ylen: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"BB zlen: expected {expected_z}, got {bb.zlen}"
        assert abs(bb.zmax - h) < TOL, f"BB zmax: expected {h}, got {bb.zmax}"
        assert abs(bb.zmin - (-h)) < TOL, f"BB zmin: expected {-h}, got {bb.zmin}"
    
        expected_vol = (square_size * square_size * h) + 2.0 * (side_w * square_size * h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        plane_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert plane_faces == total_faces, f"Face types: expected all planar; planar={plane_faces}, total={total_faces}"
    
        assert total_faces == 10, f"Total faces: expected 10, got {total_faces}"
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-9, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < 1e-9, f"Center of mass Y: expected 0, got {com.y}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520130/gpt_generated.stl')
