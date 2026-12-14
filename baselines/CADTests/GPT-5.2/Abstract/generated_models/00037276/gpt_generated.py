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
        R = 20.0          # large circle radius
        r = 10.0          # small circle radius
        d = 2.0 * R       # center distance approx equal to large diameter
        t = 6.0           # extrusion thickness (Z)
    
        assert d > abs(R - r), "For external tangents, need d > |R-r|"
    
        # --- Step 1: Compute external tangent points (top and bottom) ---
        # Circle centers: C1=(0,0) for large, C2=(d,0) for small.
        # For external tangents, the tangent line direction can be found by considering
        # the angle alpha where sin(alpha) = (R - r)/d.
        alpha = math.asin((R - r) / d)
        ca = math.cos(alpha)
        sa = math.sin(alpha)
    
        # Unit normal from C1 to tangent point (top): n_top = (sin a, cos a)
        # Then tangent points:
        # P1_top = C1 + R * n_top
        # P2_top = C2 + r * n_top
        # Bottom uses n_bot = (sin a, -cos a)
        P1_top = (R * sa, R * ca)
        P2_top = (d + r * sa, r * ca)
    
        P1_bot = (R * sa, -R * ca)
        P2_bot = (d + r * sa, -r * ca)
    
        # --- Step 2: Build a closed wire from arcs + tangent segments ---
        # Large circle arc: top -> bottom going "the long way" around the outside (left side)
        arc_large = cq.Edge.makeCircle(R, cq.Vector(0, 0, 0),
                                       cq.Vector(0, 0, 1),
                                       angle1=math.degrees(math.atan2(P1_top[1], P1_top[0])),
                                       angle2=math.degrees(math.atan2(P1_bot[1], P1_bot[0])))
    
        # Small circle arc: bottom -> top going "the long way" around the outside (right side)
        # Center at (d,0)
        angle_bot_small = math.degrees(math.atan2(P2_bot[1] - 0.0, P2_bot[0] - d))
        angle_top_small = math.degrees(math.atan2(P2_top[1] - 0.0, P2_top[0] - d))
        arc_small = cq.Edge.makeCircle(r, cq.Vector(d, 0, 0),
                                       cq.Vector(0, 0, 1),
                                       angle1=angle_bot_small,
                                       angle2=angle_top_small)
    
        seg_top = cq.Edge.makeLine(cq.Vector(*P1_top, 0), cq.Vector(*P2_top, 0))
        seg_bot = cq.Edge.makeLine(cq.Vector(*P2_bot, 0), cq.Vector(*P1_bot, 0))
    
        wire = cq.Wire.assembleEdges([arc_large, seg_bot, arc_small, seg_top])
        face = cq.Face.makeFromWires(wire)
    
        # --- Step 3: Extrude to make 3D solid ---
        result = cq.Workplane("XY").add(face).extrude(t)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents:
        # X min at -R (large circle leftmost), X max at d + r (small circle rightmost)
        exp_xlen = (d + r) - (-R)   # = d + r + R
        exp_ylen = 2.0 * R          # top/bottom governed by large circle
        exp_zlen = t
    
        assert abs(bb.xlen - exp_xlen) < TOL, f"Overall X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Overall Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"Overall Z length: expected {exp_zlen}, got {bb.zlen}"
    
        # Centering checks: should be symmetric about Y=0; and centered in Z (since extrude from plane)
        c = solid.Center()
        assert abs(c.y) < TOL, f"Center Y symmetry: expected ~0, got {c.y}"
        assert abs(c.z - (t / 2.0)) < TOL, f"Center Z: expected {t/2.0}, got {c.z}"
    
        # Face type checks: should have 2 planar end faces and 4 "side" faces:
        # - 2 cylindrical faces (from the two arcs)
        # - 2 planar faces (from the two tangent segments)
        assert result.faces("%Plane").size() == 4, (
            f"Planar faces: expected 4 (2 end caps + 2 side flats), got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 2, (
            f"Cylindrical faces: expected 2 (large+small arc sides), got {result.faces('%Cylinder').size()}"
        )
        assert result.faces().size() == 6, f"Total faces: expected 6, got {result.faces().size()}"
    
        # Volume check: Volume should be (profile area) * t
        profile_area = face.Area()
        exp_vol = profile_area * t
        got_vol = solid.Volume()
        # OCCT tolerances and edge/wire assembly can introduce small errors; allow 0.5% relative.
        rel_err = abs(got_vol - exp_vol) / exp_vol
        assert rel_err < 5e-3, f"Volume: expected {exp_vol:.3f}, got {got_vol:.3f} (rel err {rel_err:.6f})"
    
        # Containment sanity: points clearly inside should be inside; outside should be outside
        # Inside: midway between centers near y=0 should be inside the loop shape.
        assert solid.isInside((d * 0.5, 0.0, t * 0.5), tolerance=1e-6), (
            "Containment: expected midpoint inside solid but it was outside"
        )
        # Outside: far above top
        assert not solid.isInside((d * 0.5, R + 5.0, t * 0.5), tolerance=1e-6), (
            "Containment: expected point above shape to be outside but it was inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00037276/gpt_generated.stl')
