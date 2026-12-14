import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_report(shape):
        bb = shape.BoundingBox()
        return bb, f"x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f} (xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}, ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}, zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f})"
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # L profile in XY: vertical section much larger than horizontal
        H = 80.0          # total height in Y
        W = 18.0          # vertical stem width in X
        foot_len = 28.0   # horizontal foot length in X (significantly smaller than H)
        foot_thk = 14.0   # foot thickness in Y
    
        T = 12.0          # extrusion thickness in Z
    
        # Curvature: fillet vertical outside edges after extrusion
        r_vert = 4.0      # "slightly curved" vertical section outer corners
        r_inner = 2.0     # soften the inside L corner on top edges a bit
    
        # Derived expectations
        expected_x = max(W, foot_len)
        expected_y = max(H, foot_thk)
    
        # --- Step 1: Create a single closed L-shaped wire (polyline) ---
        # Coordinates define an L: union of [0..W]x[0..H] and [0..foot_len]x[0..foot_thk]
        pts = [
            (0, 0),
            (foot_len, 0),
            (foot_len, foot_thk),
            (W, foot_thk),
            (W, H),
            (0, H),
        ]
    
        wp_wire = cq.Workplane("XY").polyline(pts).close()
    
        # --- Debug: Step 1 ---
        wire = wp_wire.val()
        bb1, bb1s = _bb_report(wire)
        print("[Step 1 - L wire] BoundingBox:", bb1s)
        print(f"[Step 1 - L wire] Expected (X,Y) ~ ({expected_x:.3f}, {expected_y:.3f}) and Z ~ 0")
        print(f"[Step 1 - L wire] Edges: {wp_wire.edges().size()} (expected: 6)")
        print("[Step 1 - L wire] PASS/MISMATCH:",
              "PASS" if (abs(bb1.xlen-expected_x) < 1e-6 and abs(bb1.ylen-expected_y) < 1e-6 and wp_wire.edges().size() == 6)
              else "MISMATCH: wire extents/edge count unexpected")
    
        # --- Step 2: Extrude to a solid (no fillets yet) ---
        base_solid = wp_wire.extrude(T)
    
        # --- Debug: Step 2 ---
        solid2 = base_solid.val()
        bb2, bb2s = _bb_report(solid2)
        vol2 = solid2.Volume()
        print("[Step 2 - Extrude] BoundingBox:", bb2s)
        print(f"[Step 2 - Extrude] Expected Z thickness: {T:.3f}")
        print(f"[Step 2 - Extrude] Volume: {vol2:.3f}")
        print(f"[Step 2 - Extrude] Faces: {base_solid.faces().size()} (expected: 8 for an extruded 6-edge profile: 6 side + top + bottom)")
        print("[Step 2 - Extrude] PASS/MISMATCH:",
              "PASS" if (abs(bb2.zlen - T) < 1e-6) else "MISMATCH: extrusion thickness wrong")
    
        # --- Step 3: Add curvature (fillet) to vertical section ---
        # Fillet the two outer vertical edges (at x=0, on the outer boundary).
        # Select vertical edges, then choose the ones on the left side (<X) to represent the "vertical section" curvature.
        curved = base_solid.edges("|Z").edges("<X").fillet(r_vert)
    
        # Optionally soften the inner concave corner on the top perimeter:
        # pick top face edges near the re-entrant corner around (W, foot_thk) by using a nearest point selection technique is not allowed here,
        # so we apply a small fillet to *all* top edges; keep it small to avoid failure.
        curved = curved.faces(">Z").edges().fillet(r_inner)
    
        # --- Debug: Step 3 ---
        solid3 = curved.val()
        bb3, bb3s = _bb_report(solid3)
        cyl_faces = curved.faces("%Cylinder").size()
        print("[Step 3 - Fillets] BoundingBox:", bb3s)
        print(f"[Step 3 - Fillets] Cylindrical faces: {cyl_faces} (expected: > 0 from fillets)")
        print(f"[Step 3 - Fillets] Faces total: {curved.faces().size()} (expected: > Step 2 face count due to fillets)")
        print("[Step 3 - Fillets] PASS/MISMATCH:",
              "PASS" if (cyl_faces > 0) else "MISMATCH: no cylindrical faces created (fillet may not have applied)")
    
        result = curved
    
        # --- Final object verification ---
        TOL = 1e-3
    
        # Must be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Overall extents
        bb = result.val().BoundingBox()
        assert abs(bb.zlen - T) < TOL, f"Z thickness: expected {T}, got {bb.zlen}"
        assert abs(bb.xmin - 0.0) < 0.25, f"X min: expected near 0 (fillet may shift slightly), got {bb.xmin}"
        assert abs(bb.ymin - 0.0) < 0.25, f"Y min: expected near 0 (fillet may shift slightly), got {bb.ymin}"
        assert bb.xlen <= expected_x + 0.25, f"X length: expected <=~{expected_x}, got {bb.xlen}"
        assert bb.ylen <= expected_y + 0.25, f"Y length: expected <=~{expected_y}, got {bb.ylen}"
    
        # Proportion check: vertical section much larger than horizontal section
        assert (H / foot_len) > 2.0, f"Proportions: expected H/foot_len > 2, got {H/foot_len:.3f}"
    
        # Curvature presence check
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 2, f"Cylindrical faces: expected at least 2 from vertical fillets, got {cyl_count}"
    
        # Top and bottom faces should each exist (may still be 1 each)
        assert result.faces(">Z").size() == 1, f"Top faces at >Z: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces at <Z: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00995733/gpt_generated.stl')
