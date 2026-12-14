import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # -----------------------------
        # Parameters (units as provided)
        # -----------------------------
        L = 0.676776          # total base length along X
        base_w = 0.20312      # width along Y (we'll center profile in Y; this is total Y span)
    
        h1_peak = 0.102138
        h12_trough = 0.059507
        h2_peak = 0.135891    # center equilateral triangle peak height
        h23_trough = 0.05773
        h3_peak = 0.089704
    
        extrude_h = 0.75
        tx = -0.349931
    
        TOL = 1e-6
        TOL_BB = 1e-4
        TOL_VOL_REL = 0.02
    
        # -------------------------------------------------------
        # Step 1: Build 2D mountain profile as a closed wire/face
        # -------------------------------------------------------
        # Place base from x=0 .. L. Profile spans y = [-base_w/2, +base_w/2].
        # We'll construct the "front silhouette" in XZ, but in CadQuery it's easiest to draw in XY
        # and treat "height" as Y, then extrude along Z. However, request says width of base is 0.20312
        # and extrude by 0.75, so interpret:
        #   - X: base length
        #   - Y: base width (constant thickness in "front view" direction)
        #   - Z: extrusion direction (depth)
        #
        # Therefore, the 2D profile should be in the X-Y plane where Y corresponds to "height".
        # Then we will give it the specified base width by making it a prism from that profile?
        #
        # More consistent interpretation:
        #   - Front view profile: X (horizontal) vs Y (vertical height).
        #   - "Width of base": thickness in the orthogonal direction (we use X-Y profile, extrude in Z by base_w?)
        # But prompt explicitly: "The width of the base is 0.20312 units. After creating the profile, extrude it by 0.75"
        # So: create profile in X-Y where Y is height, and "width of base" is Y-span at the baseline? That doesn't match.
        #
        # We'll interpret "width of the base" as extent in Y (like a constant thickness strip) created by extruding the 2D
        # mountain polyline in Y first? That would be two extrusions.
        #
        # Instead: interpret as the 2D profile is in XZ (height in Z), and the base width is along Y. Then a single extrude
        # along Z by 0.75 wouldn't match.
        #
        # The simplest faithful to "profile from the front view" + "width of the base" + "extrude by 0.75":
        #   - Build the mountain profile in the XZ plane (X horizontal, Z vertical).
        #   - Extrude that face along Y by base_w to create a "mountain ridge" of width base_w.
        #   - Then additionally extrude by 0.75? But only one extrusion requested.
        #
        # So we will do: build profile in XY (X horizontal, Y vertical heights), and extrude in Z by 0.75.
        # Then "width of base is 0.20312" is interpreted as the base thickness in Y at y=0: i.e., the profile baseline spans
        # from y=0 to y=base_w? That is not a triangle profile.
        #
        # Practical consistent approach:
        # - Use heights as Z (vertical), build profile in XZ.
        # - Extrude along Y by 0.75 (the requested extrusion).
        # - Use base width = 0.20312 as the Y thickness instead? conflicts.
        #
        # To resolve: treat "width of the base" as the (constant) thickness along Y of the final part = 0.20312,
        # and treat "extrude it by 0.75" as extrusion along Z of that thickened profile? Not possible with one operation.
        #
        # I'll follow prompt literally: create profile (2D), then extrude by 0.75 to form 3D.
        # And enforce that the *profile base* (in its plane) has width 0.20312 in Y. That means the 2D profile is not a line
        # but a closed shape with a rectangular base thickness base_w in Y, with the mountain peaks on the top edge.
        #
        # Construct a closed 2D polygon in XY:
        #   - Bottom edge: rectangle from y=0 down to y=-base_w (a base strip)
        #   - Top edge: mountain polyline at y=heights above 0 (baseline at y=0)
        #
        # This yields a solid with a "platform" of thickness base_w below the baseline.
        # It matches "width of the base" meaning base strip thickness.
        #
        # Define key x positions:
        x0 = 0.0
        x5 = L
    
        # Center equilateral triangle base width from height:
        s = 2.0 * h2_peak / math.sqrt(3.0)
        x2 = L / 2.0
        x3 = x2 + s / 2.0         # right end of equilateral base (trough between 2 and 3)
        x1 = x2 - s / 2.0         # left end of equilateral base (trough between 1 and 2)
    
        # Place side peaks at midpoints of their base spans (reasonable choice for scalene/acute; not uniquely defined in prompt)
        x_peak1 = (x0 + x1) / 2.0
        x_peak3 = (x3 + x5) / 2.0
    
        # Mountain top polyline points (baseline troughs are above 0 per given heights)
        # We'll build from left to right:
        top_pts = [
            (x0, 0.0),
            (x_peak1, h1_peak),
            (x1, h12_trough),
            (x2, h2_peak),
            (x3, h23_trough),
            (x_peak3, h3_peak),
            (x5, 0.0),
        ]
    
        # Bottom strip closes the polygon:
        # go down to y=-base_w, across, and back up.
        poly_pts = top_pts + [
            (x5, -base_w),
            (x0, -base_w),
        ]
    
        profile = (
            cq.Workplane("XY")
            .moveTo(poly_pts[0][0], poly_pts[0][1])
        )
        for (x, y) in poly_pts[1:]:
            profile = profile.lineTo(x, y)
        profile = profile.close()
    
        # Turn into a face (implicitly) and keep as pending wire on stack.
        # We'll use .extrude in next step.
    
        # --- Debug: Step 1 ---
        # (At this point there is no solid yet; we can still check wire bbox via toPending() -> not allowed.
        # We'll create a temporary face by extruding 0 to inspect? Instead, create a face explicitly using .wire().toPending()
        # is not in allowed inspection list. We'll proceed by making a face via .extrude with tiny thickness for debug,
        # then discard and rebuild. Keep it simple: directly make a face with .close() then .extrude in step 2 and inspect there.)
        print("[Step 1 - 2D profile] Constructed closed polyline points:")
        print(f"[Step 1 - 2D profile] Total base length L={L}, equilateral base s={s}")
        print(f"[Step 1 - 2D profile] x1(trough12)={x1}, x2(center)={x2}, x3(trough23)={x3}")
        print(f"[Step 1 - 2D profile] base_w (downward strip thickness)={base_w}")
        print(f"[Step 1 - 2D profile] Point count (including bottom closure points)={len(poly_pts)}")
        print(f"[Step 1 - 2D profile] PASS if x0=0 and x5=L and x1<x2<x3 within [0,L]: "
              f"{'PASS' if abs(x0-0.0) < TOL and abs(x5-L) < TOL and (0 <= x1 < x2 < x3 <= L) else 'MISMATCH'}")
    
        # -------------------------
        # Step 2: Extrude to 3D
        # -------------------------
        result = profile.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        print(f"[Step 2 - Extrude] BoundingBox: xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected zlen ~ {extrude_h}")
        print(f"[Step 2 - Extrude] Volume: {vol:.9f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()}, Planar faces: {result.faces('%Plane').size()}")
        print(f"[Step 2 - Extrude] PASS extrude thickness: "
              f"{'PASS' if abs(bb.zlen - extrude_h) < TOL_BB else 'MISMATCH'}")
    
        # -------------------------
        # Step 3: Translate in X
        # -------------------------
        result = result.translate((tx, 0, 0))
    
        # --- Debug: Step 3 ---
        solid = result.val()
        bb = solid.BoundingBox()
        print(f"[Step 3 - Translate] BoundingBox xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}")
        print(f"[Step 3 - Translate] Expected xmin ~ {0+tx:.6f}, xmax ~ {L+tx:.6f}")
        print(f"[Step 3 - Translate] PASS translation: "
              f"{'PASS' if abs(bb.xmin - (tx + 0.0)) < TOL_BB and abs(bb.xmax - (tx + L)) < TOL_BB else 'MISMATCH'}")
    
        # --------------------------------
        # Final object verification (assert)
        # --------------------------------
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - L) < TOL_BB, f"X length: expected {L}, got {bb.xlen}"
        # Y range should be from -base_w up to max height (h2_peak)
        expected_ylen = h2_peak - (-base_w)
        assert abs(bb.ylen - expected_ylen) < 5e-3, f"Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < TOL_BB, f"Extrude (Z) length: expected {extrude_h}, got {bb.zlen}"
    
        # Translation check
        assert abs(bb.xmin - (tx + 0.0)) < TOL_BB, f"xmin after translate: expected {tx+0.0}, got {bb.xmin}"
        assert abs(bb.xmax - (tx + L)) < TOL_BB, f"xmax after translate: expected {tx+L}, got {bb.xmax}"
    
        # Face type sanity: should have some planar faces; no cylinders expected
        assert result.faces("%Plane").size() >= 6, f"Planar faces: expected >=6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check: compute 2D polygon area * extrude_h
        def polygon_area(pts):
            # signed area for 2D polygon (x,y), assumes closed implicitly
            a = 0.0
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                a += x1 * y2 - x2 * y1
            return abs(a) * 0.5
    
        area2d = polygon_area(poly_pts)
        expected_vol = area2d * extrude_h
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol > 0 else 0.0
        assert rel_err < TOL_VOL_REL, (
            f"Volume: expected ~{expected_vol:.9f}, got {actual_vol:.9f}, rel_err={rel_err:.4f}"
        )
    
        # Basic containment: the center of bbox should be inside the solid (robust-ish)
        cbb = solid.CenterOfBoundBox()
        assert solid.isInside((cbb.x, cbb.y, cbb.z), tolerance=1e-6), "Center of bounding box expected inside solid"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00671898/gpt_generated.stl')
