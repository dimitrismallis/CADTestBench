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
        W = 120.0        # overall X width of the U profile
        H = 80.0         # overall Y height of the U profile (open at bottom in Y)
        w_leg = 18.0     # leg (column) width (slightly larger)
        t_top = 12.0     # top bar thickness (slightly smaller than leg width)
        D = 40.0         # extrusion depth in +Z
    
        assert w_leg > t_top, "Design intent: legs should be wider than the top bar thickness"
        assert W > 2 * w_leg, "Inner cavity must have positive width"
        assert H > t_top, "Inner cavity must have positive height"
    
        # Derived inner cutout dims (to create a U profile)
        inner_w = W - 2.0 * w_leg
        inner_h = H - t_top
    
        # Position inner rectangle so it removes everything except the top bar thickness.
        # Outer top Y = +H/2. Inner top should be at +H/2 - t_top.
        inner_top = H / 2.0 - t_top
        inner_bottom = inner_top - inner_h  # equals -H/2
        inner_cy = (inner_top + inner_bottom) / 2.0  # == -t_top/2
    
        # --- Step 1: Create a solid outer block by extruding the outer rectangle ---
        result = cq.Workplane("XY").rect(W, H).extrude(D)
    
        # --- Step 2: Cut the inner void through all to form the upside-down table (U-shape) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, inner_cy)
            .rect(inner_w, inner_h)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - W) < TOL, f"Overall X width: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y height: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - D) < TOL, f"Overall Z depth: expected {D}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: (outer area - inner area) * D
        outer_area = W * H
        inner_area = inner_w * inner_h
        expected_vol = (outer_area - inner_area) * D
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # All faces should be planar for a prismatic cut
        total_faces = result.faces().size()
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == total_faces, f"Planar faces: expected all planar ({total_faces}), got {plane_faces}"
    
        # Containment tests: point inside a leg and top should be inside, point in cavity should be outside
        zmid = (bb.zmin + bb.zmax) / 2.0
    
        pt_left_leg = (-W / 2 + w_leg / 2, 0.0, zmid)
        assert solid.isInside(pt_left_leg, tolerance=1e-6), (
            f"Containment: expected inside left leg at {pt_left_leg}"
        )
    
        pt_top = (0.0, H / 2 - t_top / 2, zmid)
        assert solid.isInside(pt_top, tolerance=1e-6), (
            f"Containment: expected inside top bar at {pt_top}"
        )
    
        pt_cavity = (0.0, 0.0, zmid)
        assert (not solid.isInside(pt_cavity, tolerance=1e-6)), (
            f"Containment: expected cavity point outside at {pt_cavity}"
        )
    
        # Symmetry about YZ plane (x=0): center of mass should lie on x=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00985066/gpt_generated.stl')
