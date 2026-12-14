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
        W = 0.28043
        H = 0.02045
    
        cut_L = 0.318403
        cut_W = 0.157741
        cut_y_offset = 0.021963  # +Y offset from the midpoint of the width
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Cut-out rectangle (through cut) ---
        # Positioned: centered in X, offset in +Y by cut_y_offset.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, cut_y_offset)
            .rect(cut_L, cut_W)
            .cutThruAll()
        )
    
        # --- Step 3: Rotate entire part by -90 degrees around X axis ---
        # rotate about global origin; then re-center to origin.
        result = result.rotate((0, 0, 0), (1, 0, 0), -90)
    
        # --- Step 4: Center/align in 3D space (translate solid COM/center to origin) ---
        solid = result.val()
        c = solid.Center()
        result = result.translate((-c.x, -c.y, -c.z))
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # After -90° about X:
        # X length unchanged = L
        # Z length becomes original width = W
        # Y length becomes original height = H
        assert abs(bb.xlen - L) < TOL, f"BoundingBox X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"BoundingBox Y: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - W) < TOL, f"BoundingBox Z: expected {W}, got {bb.zlen}"
    
        # Centered at origin after translation
        cen = solid.Center()
        assert abs(cen.x) < TOL and abs(cen.y) < TOL and abs(cen.z) < TOL, (
            f"Centering: expected Center() ~ (0,0,0), got ({cen.x},{cen.y},{cen.z})"
        )
    
        # Volume check: base minus through-cut
        base_vol = L * W * H
        cut_vol = cut_L * cut_W * H
        expected_vol = base_vol - cut_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face-type sanity: only planar faces expected (box with a rectangular through-hole)
        assert result.faces("%Plane").size() == 10, (
            f"Planar faces: expected 10 (6 outer + 4 hole walls), got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Through-cut presence check using line intersection along +Y (new thickness direction)
        # After rotation, the cut offset in original +Y becomes +Z (since y' = z, z' = -y for -90 about X)
        # So the cut center is at z = -cut_y_offset.
        test_pt_inside_cut = (0.0, 0.0, -cut_y_offset)  # mid-thickness along Y after centering
        faces_hit = solid.facesIntersectedByLine(test_pt_inside_cut, (0, 1, 0))
        assert len(faces_hit) == 0, (
            f"Cut void check: expected line through cut void to hit 0 faces, got {len(faces_hit)}"
        )
    
        # And a point that should be in solid (outside cut footprint) should intersect 2 faces (entry/exit)
        test_pt_solid = (0.0, 0.0, bb.zmax - 0.001)  # near top in Z, outside cut due to z far from -offset
        faces_hit2 = solid.facesIntersectedByLine(test_pt_solid, (0, 1, 0))
        assert len(faces_hit2) == 2, (
            f"Solid thickness check: expected 2 face hits along thickness, got {len(faces_hit2)}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00002298/gpt_generated.stl')
