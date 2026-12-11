import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-2
    
        # --- Parameters / triangle definition (XY plane) ---
        # Choose 3 points making a scalene triangle with an obtuse angle at A.
        A = (0.0, 0.0)
        B = (60.0, 0.0)
        C = (-10.0, 25.0)  # With AB along +X, AC points up-left -> angle at A is obtuse.
    
        thickness = 10.0
    
        # --- Step 1: Create triangular face on XY ---
        tri_face_wp = (
            cq.Workplane("XY")
            .moveTo(A[0], A[1])
            .lineTo(B[0], B[1])
            .lineTo(C[0], C[1])
            .close()
            .wire()
            .toPending()
            .extrude(0.1, combine=False)  # tiny thickness to ensure a solid exists for inspection in this step
        )
    
        # --- Debug: Step 1 ---
        s1 = tri_face_wp.val()
        bb1 = s1.BoundingBox()
        print("[Step 1 - Triangle (tiny extrude for inspection)]")
        print(f"  BoundingBox (xlen,ylen,zlen): ({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) (expected zlen ~ 0.10)")
        print(f"  Volume: {s1.Volume():.2f} (expected > 0)")
        print(f"  Solids: {tri_face_wp.solids().size()} (expected: 1)")
        print(f"  Faces total: {tri_face_wp.faces().size()} (expected: 5 for a triangular prism)")
        print("  " + ("PASS" if tri_face_wp.solids().size() == 1 and bb1.zlen > 0 else "MISMATCH: did not form an inspectable solid"))
    
        # --- Step 2: Build final solid: triangle extruded to thickness ---
        # Rebuild cleanly (avoid cumulative numerical effects) and extrude to full thickness.
        result = (
            cq.Workplane("XY")
            .moveTo(A[0], A[1])
            .lineTo(B[0], B[1])
            .lineTo(C[0], C[1])
            .close()
            .extrude(thickness)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        print("[Step 2 - Final triangle prism extrusion]")
        print(f"  BoundingBox (xlen,ylen,zlen): ({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) (expected zlen ~ {thickness:.2f})")
        print(f"  Volume: {s2.Volume():.2f} (expected > 0)")
        print(f"  Solids: {result.solids().size()} (expected: 1)")
        print(f"  Faces total: {result.faces().size()} (expected: 5 for a triangular prism)")
        print(f"  Planar faces: {result.faces('%Plane').size()} (expected: 5)")
        print("  " + ("PASS" if abs(bb2.zlen - thickness) < 1e-6 and result.faces().size() == 5 else "MISMATCH: thickness or face count unexpected"))
    
        # --- Final object verification ---
        # Helper functions (pure math, independent from CAD kernel)
        def dist(p, q):
            return math.hypot(p[0] - q[0], p[1] - q[1])
    
        def angle_at(p, q, r):
            # angle at q in triangle p-q-r
            v1 = (p[0] - q[0], p[1] - q[1])
            v2 = (r[0] - q[0], r[1] - q[1])
            dot = v1[0] * v2[0] + v1[1] * v2[1]
            n1 = math.hypot(v1[0], v1[1])
            n2 = math.hypot(v2[0], v2[1])
            cosang = max(-1.0, min(1.0, dot / (n1 * n2)))
            return math.degrees(math.acos(cosang))
    
        # Expected geometry measures
        AB = dist(A, B)
        BC = dist(B, C)
        CA = dist(C, A)
    
        angle_A = angle_at(B, A, C)
        angle_B = angle_at(A, B, C)
        angle_C = angle_at(A, C, B)
    
        # 2D area by shoelace
        x1, y1 = A
        x2, y2 = B
        x3, y3 = C
        area2d = abs(x1*(y2-y3) + x2*(y3-y1) + x3*(y1-y2)) / 2.0
        expected_vol = area2d * thickness
    
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        # Basic solid checks
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert result.faces('%Plane').size() == 5, f"Expected 5 planar faces (triangular prism), got {result.faces('%Plane').size()}"
        assert abs(bb.zlen - thickness) < TOL, f"Expected thickness zlen={thickness}, got {bb.zlen}"
        assert final_solid.Volume() > 0, "Expected positive volume"
        assert abs(final_solid.Volume() - expected_vol) / expected_vol < 0.02, (
            f"Volume mismatch: expected ~{expected_vol:.3f}, got {final_solid.Volume():.3f}"
        )
    
        # Triangle properties: scalene (all sides different) + obtuse (one angle > 90)
        # Scalene: require at least 1mm separation between side lengths
        min_sep = 1.0
        assert abs(AB - BC) > min_sep and abs(BC - CA) > min_sep and abs(CA - AB) > min_sep, (
            f"Expected scalene triangle. Side lengths: AB={AB:.3f}, BC={BC:.3f}, CA={CA:.3f}"
        )
        assert (angle_A > 90.0) or (angle_B > 90.0) or (angle_C > 90.0), (
            f"Expected obtuse triangle (some angle > 90). Angles: A={angle_A:.2f}, B={angle_B:.2f}, C={angle_C:.2f}"
        )
    
        # Ensure top and bottom faces exist at min/max Z
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        assert top_faces == 1, f"Expected exactly 1 top face (>Z), got {top_faces}"
        assert bot_faces == 1, f"Expected exactly 1 bottom face (<Z), got {bot_faces}"
    
        # Ensure the top face is triangular (3 edges)
        top_face = result.faces(">Z").val()
        top_edges = cq.Workplane(obj=top_face).edges().size()
        assert top_edges == 3, f"Expected top face to have 3 edges (triangle), got {top_edges}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00005721/gpt_generated.stl')
