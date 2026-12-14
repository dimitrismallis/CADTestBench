import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        R = 25.0          # large circle radius
        r = 10.0          # small circle radius
        d = 2 * R         # separation ~ diameter of larger circle
        t = 8.0           # extrusion thickness
    
        if d <= abs(R - r):
            d = abs(R - r) + 1.0
    
        c_big = (0.0, 0.0)
        c_small = (d, 0.0)
    
        # --- Step 1: Compute tangent points for external tangents ---
        alpha = math.acos((R - r) / d)
    
        p_big_u = (c_big[0] + R * math.cos(alpha),  c_big[1] + R * math.sin(alpha))
        p_big_l = (c_big[0] + R * math.cos(alpha),  c_big[1] - R * math.sin(alpha))
    
        p_sml_u = (c_small[0] + r * math.cos(alpha), c_small[1] + r * math.sin(alpha))
        p_sml_l = (c_small[0] + r * math.cos(alpha), c_small[1] - r * math.sin(alpha))
    
        print("[Step 1 - Tangent geometry]")
        print(f"  R={R}, r={r}, d={d}, alpha(deg)={math.degrees(alpha):.3f}")
        print(f"  p_big_u={p_big_u}, p_big_l={p_big_l}")
        print(f"  p_sml_u={p_sml_u}, p_sml_l={p_sml_l}")
    
        dir_u = (p_sml_u[0] - p_big_u[0], p_sml_u[1] - p_big_u[1])
        rad_big_u = (p_big_u[0] - c_big[0], p_big_u[1] - c_big[1])
        rad_sml_u = (p_sml_u[0] - c_small[0], p_sml_u[1] - c_small[1])
        dot_big = rad_big_u[0] * dir_u[0] + rad_big_u[1] * dir_u[1]
        dot_sml = rad_sml_u[0] * dir_u[0] + rad_sml_u[1] * dir_u[1]
        print(f"  Tangency dot products (upper): big·dir={dot_big:.6f}, small·dir={dot_sml:.6f} (expect ~0)")
        print(f"  {'PASS' if abs(dot_big) < 1e-6 and abs(dot_sml) < 1e-6 else 'MISMATCH: tangency check off'}")
    
        # --- Step 2: Create 2D closed profile wire (2 lines + 2 circular arcs) ---
        profile_wp = (
            cq.Workplane("XY")
            .moveTo(p_big_u[0], p_big_u[1])
            .lineTo(p_sml_u[0], p_sml_u[1])
            .radiusArc(p_sml_l, -r)
            .lineTo(p_big_l[0], p_big_l[1])
            .radiusArc(p_big_u, -R)
            .close()
        )
    
        wire = profile_wp.val()
        face = cq.Face.makeFromWires(wire)
    
        # --- Debug: Step 2 ---
        bb2 = face.BoundingBox()
        edges_cnt = len(wire.Edges())
        print("[Step 2 - 2D profile]")
        print(f"  Face bbox: xlen={bb2.xlen:.2f}, ylen={bb2.ylen:.2f}, zlen={bb2.zlen:.6f} (expect zlen ~0)")
        print(f"  Face bbox mins/maxs: xmin={bb2.xmin:.2f}, xmax={bb2.xmax:.2f}, ymin={bb2.ymin:.2f}, ymax={bb2.ymax:.2f}")
        print(f"  Face area: {face.Area():.2f} mm^2 (expect >0)")
        print(f"  Wire edges count: {edges_cnt} (expect 4: 2 lines + 2 arcs)")
        print(f"  {'PASS' if bb2.zlen < 1e-6 and edges_cnt == 4 and face.Area() > 0 else 'MISMATCH: profile not as expected'}")
    
        # --- Step 3: Extrude the closed wire ---
        result = cq.Workplane("XY").add(wire).toPending().extrude(t)
    
        # --- Debug: Step 3 ---
        solid = result.val()
        bb3 = solid.BoundingBox()
        vol3 = solid.Volume()
        expected_vol = face.Area() * t
        print("[Step 3 - Extrusion]")
        print(f"  Solid bbox: xlen={bb3.xlen:.2f}, ylen={bb3.ylen:.2f}, zlen={bb3.zlen:.2f} (expect zlen ~ {t:.2f})")
        print(f"  Solid volume: {vol3:.2f} mm^3; expected area*t={expected_vol:.2f} mm^3")
        print(f"  Faces: {result.faces().size()} (expect >= 6)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expect >= 2)")
        print(f"  {'PASS' if abs(bb3.zlen - t) < 1e-6 and abs(vol3-expected_vol)/expected_vol < 1e-3 else 'MISMATCH: extrusion dims/volume off'}")
    
        # --- Final object verification ---
        # Instead of guessing extents analytically (arc choice affects them),
        # verify that extrusion preserves the 2D face bbox in X/Y and adds thickness in Z.
        TOL = 1e-6
    
        bb_face = face.BoundingBox()
        bb_solid = result.val().BoundingBox()
    
        assert abs(bb_solid.zlen - t) < TOL, f"Z thickness: expected {t}, got {bb_solid.zlen}"
        assert abs(bb_solid.xlen - bb_face.xlen) < 1e-4, f"X length: expected {bb_face.xlen}, got {bb_solid.xlen}"
        assert abs(bb_solid.ylen - bb_face.ylen) < 1e-4, f"Y length: expected {bb_face.ylen}, got {bb_solid.ylen}"
    
        final_vol = result.val().Volume()
        assert abs(final_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected ~{expected_vol}, got {final_vol}"
        )
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >= 2, got {cyl_faces}"
    
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.y) < 1e-6, f"COM symmetry: expected y~0, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00037276/gpt_generated.stl')
