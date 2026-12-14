import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-2
    
        # Parameters
        thickness = 12.0
    
        # "Pentagon-like" outline with two "broken" top edges (each broken into 2 segments)
        p0 = (-35.0, -20.0)  # bottom-left
        p1 = ( 35.0, -20.0)  # bottom-right
        p2 = ( 25.0,   8.0)  # right-top-ish corner
        p3 = (  0.0,  30.0)  # top peak
        p4 = (-25.0,   8.0)  # left-top-ish corner
    
        # Kink points: nearly collinear with adjoining points => obtuse angle close to 180°
        kink2 = ( 12.5,  19.2)  # breaks p2<->p3 top-right edge into two segments
        kink1 = (-12.5,  19.2)  # breaks p4<->p3 top-left edge into two segments
    
        pts = [p0, p1, p2, kink2, p3, kink1, p4]
        expected_edges = len(pts)  # closed polyline => same number of edges as points
        expected_vertices = len(pts)
    
        # --- Step 1: Create closed 2D profile (wire) on XY ---
        profile = cq.Workplane("XY").polyline(pts).close()
    
        # --- Debug: Step 1 ---
        # Inspect the resulting wire from the workplane
        wire_count = profile.wires().size()
        edge_count = profile.edges().size()
        vert_count = profile.vertices().size()
        w = profile.wires().val()
        wbb = w.BoundingBox()
        print(f"[Step 1 - Profile wire] wires: {wire_count} (expected: 1)")
        print(f"[Step 1 - Profile wire] edges: {edge_count} (expected: {expected_edges})")
        print(f"[Step 1 - Profile wire] vertices: {vert_count} (expected: {expected_vertices})")
        print(f"[Step 1 - Profile wire] Wire BB: x={wbb.xlen:.2f}, y={wbb.ylen:.2f}, z={wbb.zlen:.2f} (expected z~0)")
        print("[Step 1 - Profile wire] PASS/MISMATCH:",
              "PASS" if wire_count == 1 and edge_count == expected_edges else "MISMATCH: wire not as expected")
    
        # --- Step 2: Extrude profile into a solid ---
        result = profile.extrude(thickness)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f} (expected z={thickness:.2f})")
        print(f"[Step 2 - Extrude] Volume: {solid.Volume():.2f}")
        print(f"[Step 2 - Extrude] Solids: {result.solids().size()} (expected: 1)")
        print(f"[Step 2 - Extrude] Faces total: {result.faces().size()} (expected: 2 + {expected_edges} = {expected_edges+2})")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: all faces planar)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print("[Step 2 - Extrude] PASS/MISMATCH:",
              "PASS" if abs(bb.zlen - thickness) < TOL and result.faces('%Cylinder').size() == 0 else "MISMATCH: extrude/types wrong")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert abs(bb.zlen - thickness) < TOL, f"Thickness (Z): expected {thickness}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"Z max: expected {thickness}, got {bb.zmax}"
    
        # Face type checks
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"All faces should be planar; planar={result.faces('%Plane').size()}, total={result.faces().size()}"
        )
    
        # Deterministic face count for a prism extruded from an N-edge polygon wire: N side faces + 2 caps
        expected_faces = expected_edges + 2
        assert result.faces().size() == expected_faces, f"Face count: expected {expected_faces}, got {result.faces().size()}"
    
        # Top face should preserve the 2D edge segmentation (7 edges on top perimeter)
        top = result.faces(">Z")
        assert top.size() == 1, f"Top face count: expected 1, got {top.size()}"
        assert top.edges().size() == expected_edges, f"Top face edge count: expected {expected_edges}, got {top.edges().size()}"
    
        # Verify "broken" top edges have obtuse angles near 180° at kink1 and kink2 (based on intended 2D points)
        def angle_at(prev_pt, mid_pt, next_pt) -> float:
            ax, ay = prev_pt[0] - mid_pt[0], prev_pt[1] - mid_pt[1]
            bx, by = next_pt[0] - mid_pt[0], next_pt[1] - mid_pt[1]
            da = math.hypot(ax, ay)
            db = math.hypot(bx, by)
            assert da > 1e-9 and db > 1e-9, "Degenerate angle computation (zero-length segment)"
            dot = ax * bx + ay * by
            c = max(-1.0, min(1.0, dot / (da * db)))
            return math.degrees(math.acos(c))
    
        ang_k1 = angle_at(p4, kink1, p3)  # breaks the top-left edge
        ang_k2 = angle_at(p3, kink2, p2)  # breaks the top-right edge
    
        assert 170.0 < ang_k1 < 179.9, f"Kink1 angle: expected (170,179.9) deg, got {ang_k1:.2f}"
        assert 170.0 < ang_k2 < 179.9, f"Kink2 angle: expected (170,179.9) deg, got {ang_k2:.2f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00039777/gpt_generated.stl')
