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
        L = 80.0   # overall length in X
        W = 50.0   # overall width in Y
        T = 6.0    # thickness in Z
    
        inset = 6.0     # distance of hole centers from each edge
        hole_d = 4.0    # through-hole diameter
    
        # --- Step 1: Base rectangular plate ---
        result = cq.Workplane("XY").box(L, W, T, centered=True)
    
        # --- Step 2-4: Four corner through-holes (near corners) ---
        # Use an inset construction rectangle and place holes at its vertices.
        result = (
            result
            .faces(">Z").workplane()
            .rect(L - 2 * inset, W - 2 * inset, forConstruction=True)
            .vertices()
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Centered about origin (since box centered=True)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Solid center: expected near (0,0,0), got ({c.x:.4f},{c.y:.4f},{c.z:.4f})"
        )
    
        # Ensure it's a single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Hole verification: 4 cylindrical faces for 4 through-holes
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 4, f"Cylindrical faces (through-holes): expected 4, got {cyl_faces}"
    
        # Check volume against analytic expectation (plate minus 4 cylindrical holes)
        plate_vol = L * W * T
        hole_vol = 4 * math.pi * (hole_d / 2.0) ** 2 * T
        expected_vol = plate_vol - hole_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4%})"
        )
    
        # Hole location sanity: along a vertical line near each corner we should intersect 2 faces
        # (top and bottom annular faces) + the cylindrical face is not intersected by the line unless it passes through it.
        # We'll instead verify that at each expected hole center, a vertical line intersects >=2 faces (top/bottom)
        # AND a point slightly inside the hole is NOT inside the solid.
        centers = [
            ( (L/2 - inset),  (W/2 - inset)),
            (-(L/2 - inset),  (W/2 - inset)),
            ( (L/2 - inset), -(W/2 - inset)),
            (-(L/2 - inset), -(W/2 - inset)),
        ]
        for (x, y) in centers:
            # Point at mid-thickness should be in the hole void, thus not inside solid
            assert not solid.isInside((x, y, 0.0), tolerance=1e-6), (
                f"Hole void check at ({x},{y},0): expected not inside solid, but isInside returned True"
            )
            # Point just outside hole radius should be inside solid
            assert solid.isInside((x + hole_d, y, 0.0), tolerance=1e-6), (
                f"Material check near hole at ({x},{y},0): expected inside solid just outside hole, got False"
            )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00006578/gpt_generated.stl')
