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
        L = 80.0
        W = 40.0
        T = 10.0
    
        fillet_r = 6.0
    
        hole_d = 4.0
        hole_r = hole_d / 2.0
    
        hole_x_offset_from_corner = 10.0
        hole_y_offset_from_edge = 9.0
    
        x_pos = (L / 2.0) - hole_x_offset_from_corner
        y_pos = (W / 2.0) - hole_y_offset_from_edge
    
        # --- Step 1: Extrude rectangle as a solid (box) ---
        result = cq.Workplane("XY").box(L, W, T, centered=(True, True, False))  # z in [0, T]
    
        # --- Step 2: Round two corners on the same long edge (+Y) ---
        # Select the two top edges located at max Y and fillet them.
        result = result.faces(">Z").edges(">Y").fillet(fillet_r)
    
        # --- Step 3: Two evenly-spaced through holes near those rounded corners on the +Y side ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(-x_pos, y_pos), (x_pos, y_pos)])
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should match the original box extents
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - T) < TOL, f"Z max: expected {T}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # The model should contain at least the 2 cylindrical faces from the two through holes.
        # (Fillets can also generate cylindrical faces depending on kernel classification.)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >=2 (at least two holes), got {cyl_faces}"
    
        # On the top face there should be exactly two circular edges corresponding to the two holes
        top_circles = result.faces(">Z").edges("%Circle").size()
        assert top_circles == 2, f"Top circular edges: expected 2 (two hole rims), got {top_circles}"
    
        # Fillets add extra faces beyond a plain drilled box (which would have 8 faces total: 6 planar + 2 cylindrical)
        total_faces = result.faces().size()
        assert total_faces > 8, f"Total face count: expected >8 due to fillets, got {total_faces}"
    
        # Check holes exist at specified XY by line intersection along -Z
        axis = (0, 0, 1)
        for i, (hx, hy) in enumerate([(-x_pos, y_pos), (x_pos, y_pos)], start=1):
            p = (hx, hy, bb.zmax + 5.0)
            hit_faces = solid.facesIntersectedByLine(p, axis, tol=1e-4, direction="Opposite")
            assert len(hit_faces) >= 2, (
                f"Hole {i} intersection: expected >=2 intersected faces along -Z, "
                f"got {len(hit_faces)} at (x={hx}, y={hy})"
            )
    
        # Volume bounds: must be less than box minus holes (fillet removes additional material)
        box_vol = L * W * T
        holes_vol = 2.0 * (math.pi * hole_r * hole_r * T)
        upper = box_vol - holes_vol
        actual_vol = solid.Volume()
        assert actual_vol < upper + 1e-6, f"Volume upper bound: expected <= {upper:.3f}, got {actual_vol:.3f}"
        assert actual_vol > upper * 0.80, f"Volume lower bound: expected >= {upper*0.80:.3f}, got {actual_vol:.3f}"
    
        # Symmetry in X should remain (holes & fillets symmetric in X)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM X symmetry: expected ~0, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00986712/gpt_generated.stl')
