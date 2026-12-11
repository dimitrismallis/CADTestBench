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
        # --- Parameters (units as given; treated as mm) ---
        L = 1.08869      # overall length in X
        W = 0.870954     # overall width in Y
        T = 0.108869     # thickness in Z
        fillet_r = 0.217746
    
        hole_d = 0.195965
        hole_r = hole_d / 2.0
        hole_x_from_left = 0.228625
    
        # Interpret "centered just below the top edges" as centered on a line
        # tangent to the top fillet arcs: y = +W/2 - fillet_r
        hole_y = (W / 2.0) - fillet_r
        hole_x = (-L / 2.0) + hole_x_from_left
    
        # --- Step 1: 2D sketch: rectangle with only the two top corners filleted ---
        sk = (
            cq.Sketch()
            .rect(L, W)
            .vertices(">Y")
            .fillet(fillet_r)
        )
    
        # --- Step 2: Extrude to thickness ---
        tag = cq.Workplane("XY").placeSketch(sk).extrude(T)
    
        # --- Step 3: Cut circular through-hole from top face ---
        result = (
            tag.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(hole_x, hole_y)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces:
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (2 fillets + 1 hole), got {cyl_faces}"
    
        # Circular edges include: 2 hole rims + 4 fillet arc edges (top/bottom on 2 corners) = 6
        circ_edges = result.edges("%Circle").size()
        assert circ_edges == 6, f"Circular edges: expected 6 (2 hole + 4 fillet arcs), got {circ_edges}"
    
        # Identify hole rims by diameter ~ hole_d (fillet arcs have diameter ~ 2*fillet_r)
        hole_edges = []
        for e in result.edges("%Circle").vals():
            ebb = e.BoundingBox()
            d_est = 0.5 * (ebb.xlen + ebb.ylen)
            if abs(d_est - hole_d) < 5e-3:
                hole_edges.append(e)
        assert len(hole_edges) == 2, f"Hole rim circular edges by diameter: expected 2, got {len(hole_edges)}"
    
        # Verify hole rim centers (top and bottom) match expected x,y and z at +/-T/2
        centers = [e.CenterOfBoundBox() for e in hole_edges]
        # sort by z
        centers.sort(key=lambda v: v.z)
        c_bot, c_top = centers[0], centers[1]
    
        assert abs(c_top.x - hole_x) < 2e-3, f"Hole center X (top): expected {hole_x}, got {c_top.x}"
        assert abs(c_top.y - hole_y) < 2e-3, f"Hole center Y (top): expected {hole_y}, got {c_top.y}"
        assert abs(c_top.z - (T / 2.0)) < 2e-3, f"Top rim Z: expected {T/2.0}, got {c_top.z}"
    
        assert abs(c_bot.x - hole_x) < 2e-3, f"Hole center X (bottom): expected {hole_x}, got {c_bot.x}"
        assert abs(c_bot.y - hole_y) < 2e-3, f"Hole center Y (bottom): expected {hole_y}, got {c_bot.y}"
        assert abs(c_bot.z - (-T / 2.0)) < 2e-3, f"Bottom rim Z: expected {-T/2.0}, got {c_bot.z}"
    
        # Volume check (approx analytic)
        rect_area = L * W
        corner_delta = 2.0 * (fillet_r**2 - (math.pi * fillet_r**2) / 4.0)
        base_area = rect_area - corner_delta
        hole_area = math.pi * hole_r**2
        expected_vol = (base_area - hole_area) * T
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.03, f"Volume: expected ~{expected_vol}, got {actual_vol}, rel_err={rel_err}"
    
        # Y symmetry should remain
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-4, f"Center of mass Y: expected ~0 due to Y symmetry, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670266/gpt_generated.stl')
