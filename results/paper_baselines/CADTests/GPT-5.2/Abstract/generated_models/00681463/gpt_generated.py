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
        H = 12.0   # height in Z
        R = 8.0    # edge fillet radius
    
        assert 0 < R <= min(L, W) / 2.0, "Fillet radius must fit inside the rectangle"
    
        # --- Step 1: Create base rectangular prism ---
        base = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Fillet the 4 vertical edges to make rounded corners ---
        result = base.edges("|Z").fillet(R)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions should remain L x W x H after edge fillet
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Centering about origin in X/Y, and bottom at Z=0
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"BB center X: expected 0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"BB center Y: expected 0, got {cbb.y}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom Z: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Top Z: expected {H}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Face types:
        # - 6 planar faces (top, bottom, and 4 side faces)
        # - 4 cylindrical faces from the corner fillets
        n_planar = result.faces("%Plane").size()
        n_cyl = result.faces("%Cylinder").size()
        assert n_planar == 6, f"Planar face count: expected 6, got {n_planar}"
        assert n_cyl == 4, f"Cylindrical face count: expected 4, got {n_cyl}"
    
        # Top face boundary should include 4 circular arc edges (quarter-circles) due to fillets
        top_circular_edges = result.faces(">Z").edges("%Circle").size()
        bot_circular_edges = result.faces("<Z").edges("%Circle").size()
        assert top_circular_edges == 4, f"Top face circular edges: expected 4, got {top_circular_edges}"
        assert bot_circular_edges == 4, f"Bottom face circular edges: expected 4, got {bot_circular_edges}"
    
        # Volume check: area(rounded rectangle)*H
        # area = L*W - 4*R^2 + pi*R^2
        area_rounded = L * W - 4.0 * (R * R) + math.pi * (R * R)
        expected_vol = area_rounded * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Symmetry / center of mass
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"COM Y: expected 0, got {com.y}"
        assert abs(com.z - H / 2.0) < TOL, f"COM Z: expected {H/2.0}, got {com.z}"
    
        # Inside/outside spot checks (pick points away from corners)
        assert solid.isInside((0, 0, H / 2.0), tolerance=1e-6), "Point (0,0,H/2) expected inside solid"
        assert solid.isInside((L/2.0 - R - 1.0, 0, H / 2.0), tolerance=1e-6), "Point near +X side expected inside"
        assert not solid.isInside((L / 2.0 + 0.5, 0, H / 2.0), tolerance=1e-6), "Point outside +X expected outside"
        assert not solid.isInside((0, W / 2.0 + 0.5, H / 2.0), tolerance=1e-6), "Point outside +Y expected outside"
        assert not solid.isInside((0, 0, H + 0.5), tolerance=1e-6), "Point above top expected outside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00681463/gpt_generated.stl')
