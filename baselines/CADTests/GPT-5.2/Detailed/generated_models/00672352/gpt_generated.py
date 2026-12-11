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
        L = 0.75
        W = 0.375
        H = 0.015611
    
        hole_d = 0.09375
        pad = 0.015625
        hole_r = hole_d / 2.0
    
        # Hole center measured from top-right corner inward by pad
        hx = L / 2.0 - pad
        hy = W / 2.0 - pad
    
        # --- Step 1: Base rectangular prism (centered at origin) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Cut a guaranteed through-hole from the top face near top-right corner ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(hx, hy)
            .circle(hole_r)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-4  # tight tolerance since numbers are small
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Bounding box center should be at origin
        bb_center = solid.CenterOfBoundBox()
        assert abs(bb_center.x) < TOL and abs(bb_center.y) < TOL and abs(bb_center.z) < TOL, (
            f"Bounding box center: expected near (0,0,0), got ({bb_center.x},{bb_center.y},{bb_center.z})"
        )
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Face type counts: 6 planar + 1 cylindrical
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        assert planar_faces == 6, f"Planar faces: expected 6, got {planar_faces}"
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (through-hole), got {cyl_faces}"
        assert total_faces == 7, f"Total faces: expected 7 (6 planar + 1 cylinder), got {total_faces}"
    
        # Circular edges: top + bottom rims = 2
        circ_edges = result.edges("%Circle").size()
        assert circ_edges == 2, f"Circular edges: expected 2 (hole rims), got {circ_edges}"
    
        # Volume check: plate volume minus full-thickness cylinder volume
        plate_vol = L * W * H
        hole_vol = math.pi * (hole_r ** 2) * H
        expected_vol = plate_vol - hole_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Hole location check with line intersection
        faces_hit = solid.facesIntersectedByLine((hx, hy, 0), (0, 0, 1))
        assert len(faces_hit) >= 3, f"Hole line intersection: expected >=3 faces hit, got {len(faces_hit)}"
    
        # Verify hole padding definition (coordinates relative to edges)
        assert abs(hx - (L / 2.0 - pad)) < TOL, f"Hole X center: expected {L/2.0 - pad}, got {hx}"
        assert abs(hy - (W / 2.0 - pad)) < TOL, f"Hole Y center: expected {W/2.0 - pad}, got {hy}"
    
        # Void/material point checks
        assert not solid.isInside((hx, hy, 0.0), tolerance=1e-6), (
            f"Hole void check: expected point ({hx},{hy},0) to be outside (in hole), but isInside=True"
        )
        assert solid.isInside((0.0, 0.0, 0.0), tolerance=1e-6), (
            "Material check: expected center point (0,0,0) to be inside the solid, but isInside=False"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00672352/gpt_generated.stl')
