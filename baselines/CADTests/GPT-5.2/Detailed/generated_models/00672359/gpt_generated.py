import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        s = 0.32592
        t = 0.023387
    
        # --- Step 1-2: 2D outline (square + attached right triangle) on XY ---
        # Square centered at origin: x,y in [-s/2, +s/2]
        # Triangle attached on top edge (y = +s/2):
        # right angle at top-left square corner (-s/2, +s/2),
        # with legs along +X (to +s/2,+s/2) and +Y (to -s/2, +3s/2).
        # Combined outline is a simple polygon:
        pts = [
            (-s/2, -s/2),     # bottom-left
            ( s/2, -s/2),     # bottom-right
            ( s/2,  s/2),     # top-right
            (-s/2,  3*s/2),   # triangle apex (up from top-left)
            (-s/2,  s/2),     # top-left (back down)
        ]
    
        profile = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
        )
    
        # --- Step 3: Extrude to create the 3D object ---
        result = profile.extrude(t)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # 1) Topology: one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # 2) Bounding box dimensions
        # X span should be exactly the square width s
        assert abs(bb.xlen - s) < TOL, f"X length: expected {s}, got {bb.xlen}"
        # Y span: from -s/2 to +3s/2 => 2s
        assert abs(bb.ylen - 2*s) < TOL, f"Y length: expected {2*s}, got {bb.ylen}"
        # Z span: extrusion thickness t
        assert abs(bb.zlen - t) < TOL, f"Z length: expected {t}, got {bb.zlen}"
    
        # 3) Location sanity: centered in X, but shifted in +Y
        # Expected bbox center: x=0, y= (+(-s/2)+(+3s/2))/2 = s/2, z=t/2
        cx = (bb.xmin + bb.xmax) / 2
        cy = (bb.ymin + bb.ymax) / 2
        cz = (bb.zmin + bb.zmax) / 2
        assert abs(cx - 0.0) < TOL, f"BBox center X: expected 0, got {cx}"
        assert abs(cy - (s/2)) < TOL, f"BBox center Y: expected {s/2}, got {cy}"
        assert abs(cz - (t/2)) < TOL, f"BBox center Z: expected {t/2}, got {cz}"
    
        # 4) Volume check: area * thickness
        # Area = square (s^2) + right triangle (s^2 / 2)
        expected_area = s*s + 0.5*s*s
        expected_vol = expected_area * t
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(1e-9, expected_vol * 1e-3), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # 5) Point containment checks (inside vs outside)
        # Inside square region (near center of square)
        assert solid.isInside((0, 0, t/2), tolerance=1e-9), "Containment: expected point inside square region"
        # Inside triangle-only region (above the square top edge, near left side)
        assert solid.isInside((-s/4, s, t/2), tolerance=1e-9), "Containment: expected point inside triangle region"
        # Outside (to the right of the shape)
        assert not solid.isInside((s, 0, t/2), tolerance=1e-9), "Containment: expected point outside (right side)"
        # Outside (above triangle apex)
        assert not solid.isInside((0, 2*s, t/2), tolerance=1e-9), "Containment: expected point outside (above apex)"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00672359/gpt_generated.stl')
