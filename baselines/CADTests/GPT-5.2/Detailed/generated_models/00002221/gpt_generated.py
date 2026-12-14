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
        # --- Parameters (units as given by prompt) ---
        L = 0.0625   # rectangle length
        W = 0.75     # rectangle width
        H = 0.0034   # rectangle height/thickness
    
        # Small overlap to ensure boolean fuse creates a single solid (geometrically negligible)
        eps = 1e-4  # 0.0001 units
    
        # --- Step 1: Create the "floor" plate (thin box in XY, thickness in Z) ---
        floor = cq.Workplane("XY").box(L, W, H, centered=(True, True, True))
    
        # --- Step 2: Create the "wall" plate, perpendicular and sharing the elongated edge ---
        # Wall oriented so: thickness along X (=H), width along Y (=W), length along Z (=L)
        wall = (
            cq.Workplane("XY")
            .box(H, W, L, centered=(True, True, True))
            # Nominal placement to meet at x=+L/2 and z=+H/2, then nudge by -eps in X and Z to overlap slightly
            .translate((L/2 + H/2 - eps, 0, L/2 + H/2 - eps))
        )
    
        # --- Step 3: Union into final corner ---
        result = floor.union(wall)
    
        # --- Final object verification ---
        TOL = 2e-5
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should still be essentially L+H in X and Z, and W in Y (eps is tiny)
        assert abs(bb.xlen - (L + H)) < 5e-4, f"BB xlen: expected ~{L+H}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"BB ylen: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (L + H)) < 5e-4, f"BB zlen: expected ~{L+H}, got {bb.zlen}"
    
        # Should still start at approx -L/2, -W/2, -H/2
        assert abs(bb.xmin - (-L/2)) < 5e-4, f"BB xmin: expected ~{-L/2}, got {bb.xmin}"
        assert abs(bb.ymin - (-W/2)) < TOL, f"BB ymin: expected {-W/2}, got {bb.ymin}"
        assert abs(bb.zmin - (-H/2)) < 5e-4, f"BB zmin: expected ~{-H/2}, got {bb.zmin}"
    
        # Single solid after union (overlap ensures fuse)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume: two boxes minus their overlap region due to eps nudge.
        # Overlap sizes:
        # - in X: wall spans [L/2 - eps, L/2 + H - eps], floor spans [-L/2, L/2] => overlap length = eps
        # - in Z: wall spans [H/2 - eps, H/2 + L - eps], floor spans [-H/2, H/2] => overlap length = eps
        # - in Y: both span full W
        expected_vol = 2 * (L * W * H) - (eps * W * eps)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 5e-4, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # All faces planar
        n_plane = result.faces("%Plane").size()
        n_faces = result.faces().size()
        assert n_plane == n_faces, (
            f"Planar faces: expected all faces planar, got planes={n_plane} total={n_faces}"
        )
        assert 10 <= n_faces <= 12, f"Total faces: expected between 10 and 12, got {n_faces}"
    
        # Containment checks (robust against eps):
        assert solid.isInside((-L/4, 0, 0), tolerance=1e-7), "Containment: expected point inside floor plate"
        assert solid.isInside((L/2 + H/2 - 2*eps, 0, H/2 + L/2), tolerance=1e-7), "Containment: expected point inside wall plate"
        assert not solid.isInside((L/2 + H + 0.01, 0, -H/2 - 0.01), tolerance=1e-7), (
            "Containment: expected point outside the solid"
        )
    
        # Ensure there are long edges along Y (width direction)
        assert result.edges("|Y").size() >= 4, f"Edges |Y: expected >=4, got {result.edges('|Y').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00002221/gpt_generated.stl')
