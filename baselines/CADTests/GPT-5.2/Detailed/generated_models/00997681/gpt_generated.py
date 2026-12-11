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
        L = 0.058594   # length (X)
        W = 0.75       # width  (Y)
        H = 0.216797   # height (Z)
        r_nom = H - 0.1875  # requested fillet radius
    
        # Avoid degenerate "exactly half" fillet on the tiny L dimension (OCCT may fail when tangent/degenerate).
        r_max = min(L, W) / 2.0
        eps = 1e-5
        r = min(r_nom, r_max - eps)
    
        assert r > 0, f"Fillet radius must be positive. Computed r={r}"
        assert r <= r_nom + 1e-12, f"Internal: r should not exceed nominal. r={r}, r_nom={r_nom}"
    
        # --- Step 1: Create base 3D rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Fillet exactly two vertical corner edges on the +Y side ---
        corner1 = ( L/2.0,  W/2.0, 0.0)
        corner2 = (-L/2.0,  W/2.0, 0.0)
    
        result = result.edges("|Z").edges(cq.selectors.NearestToPointSelector(corner1)).fillet(r)
        result = result.edges("|Z").edges(cq.selectors.NearestToPointSelector(corner2)).fillet(r)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents unchanged
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Feature checks
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two filleted vertical edges), got {cyl_faces}"
    
        z_planar = result.faces("%Plane").faces("|Z").size()
        assert z_planar == 2, f"Horizontal planar faces: expected 2 (top & bottom), got {z_planar}"
    
        circ_edges = result.edges("%Circle").size()
        assert circ_edges == 4, f"Circular edges: expected 4 (2 fillets × top/bottom arcs), got {circ_edges}"
    
        # Volume check:
        # For an edge fillet of radius r at a 90° external corner, the removed cross-section area is:
        #   A_removed = r^2 - (pi*r^2/4) = r^2*(1 - pi/4)
        # Volume removed per vertical edge is A_removed * H
        # Two edges removed:
        removed = 2.0 * (r * r) * (1.0 - math.pi / 4.0) * H
        expected_vol = (L * W * H) - removed
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / max(expected_vol, 1e-12)
        assert rel_err < 5e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol} "
            f"(rel err {rel_err}; r_used={r})"
        )
    
        # Mass properties: symmetric in X, shifted toward -Y
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 5e-6, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
        assert com.y < 0, f"Center of mass Y: expected < 0 (shift toward -Y due to +Y fillets), got {com.y}"
    
        # Ensure radius close to the intended one (small backoff allowed)
        assert abs(r - r_nom) < 5e-4, f"Fillet radius used: expected ~{r_nom}, got {r}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997681/gpt_generated.stl')
