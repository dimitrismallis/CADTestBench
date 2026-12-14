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
        L = 60.0          # overall length in X
        W = 40.0          # overall width in Y
        T = 3.0           # marginal/small extrusion thickness in Z
    
        hole_d = 4.0
        hole_r = hole_d / 2.0
    
        # hole location near the top-right corner, with a margin from edges
        margin_x = 6.0
        margin_y = 6.0
        hx = L/2.0 - margin_x
        hy = W/2.0 - margin_y
    
        # --- Step 1: Sketch rectangle on XY plane ---
        # Centered rectangle for predictable coordinates.
        result = cq.Workplane("XY").rect(L, W)
    
        # --- Step 2: Extrude marginally in +Z to create a thin plate ---
        result = result.extrude(T)
    
        # --- Step 3: Create a small circular through-hole near top-right on top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(hx, hy)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Z placement should be from 0..T because extrude defaults to +Z from sketch plane
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - T) < TOL, f"zmax: expected {T}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: one from the hole wall
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (hole wall), got {cyl_faces}"
    
        # Volume check: plate volume minus cylindrical hole volume
        expected_vol = L * W * T - (math.pi * (hole_r ** 2) * T)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.3%})"
    
        # Hole position checks using point-in-solid tests
        # Point along the hole axis mid-thickness should be outside the solid due to through-hole.
        mid_z = T / 2.0
        assert not solid.isInside((hx, hy, mid_z), tolerance=1e-6), (
            f"Hole axis point should be void at ({hx},{hy},{mid_z}) but isInside returned True"
        )
    
        # A point near the opposite corner should be inside (confirm hole isn't mistakenly mirrored/centered)
        px = -L/2.0 + margin_x
        py = -W/2.0 + margin_y
        assert solid.isInside((px, py, mid_z), tolerance=1e-6), (
            f"Opposite corner point should be solid at ({px},{py},{mid_z}) but isInside returned False"
        )
    
        # Ensure hole is not too close to the edges (sanity on margins)
        assert (L/2.0 - hx) > hole_r + 0.5, f"Hole too close to +X edge: edge margin {L/2.0 - hx}, hole_r {hole_r}"
        assert (W/2.0 - hy) > hole_r + 0.5, f"Hole too close to +Y edge: edge margin {W/2.0 - hy}, hole_r {hole_r}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00672352/gpt_generated.stl')
