import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        W = 40.0                 # thin rectangle width
        H = W / 20.0             # thin rectangle height (~1/20th width)
        S1 = W / 2.0             # first square side (~half width)
        S2 = 0.9 * S1            # second square slightly smaller
        D = 20.0 * W             # extrusion depth (~20x width)
    
        # Derived key coordinates for the 2D outline in XY
        xL = -W / 2.0
        xR =  W / 2.0
        y0 = 0.0
        yH = H
    
        # First square: bottom-right at (xR, yH), side S1; bottom-left should lie on x=0
        x1L = xR - S1     # expected = 0
        x1R = xR
        y1B = yH
        y1T = yH + S1
    
        # Second square: bottom-right at top-right of first square (x1R, y1T), side S2
        x2R = x1R
        y2B = y1T
        x2L = x2R - S2
        y2T = y2B + S2
    
        expected_xlen = W
        expected_ylen = H + S1 + S2
        expected_area = W * H + (S1 * S1) + (S2 * S2)
    
        # --- Step 1: Create closed 2D side profile wire by tracing outer boundary ---
        profile_wire_wp = (
            cq.Workplane("XY")
            .moveTo(xL, y0)                # A
            .lineTo(xR, y0)                # B
            .lineTo(xR, y2B)               # C
            .lineTo(x2R, y2T)              # D
            .lineTo(x2L, y2T)              # E
            .lineTo(x2L, y2B)              # F
            .lineTo(x1L, y2B)              # G
            .lineTo(x1L, y1B)              # H
            .lineTo(xL, yH)                # I
            .close()                       # back to A
            .wire()
        )
        wire = profile_wire_wp.val()
        face = cq.Face.makeFromWires(wire)
    
        # --- Debug: Step 1 ---
        bb2 = face.BoundingBox()
        area2 = face.Area()
        print("[Step 1 - 2D profile] Face bounding box (XY): "
              f"xlen={bb2.xlen:.2f}, ylen={bb2.ylen:.2f}, zlen={bb2.zlen:.2f}")
        print(f"[Step 1 - 2D profile] Expected xlen={expected_xlen:.2f}, expected ylen={expected_ylen:.2f}")
        print(f"[Step 1 - 2D profile] Area={area2:.2f}, expected≈{expected_area:.2f}")
        print(f"[Step 1 - 2D profile] Wire edges count={len(wire.Edges()):d} (informational)")
        print("[Step 1 - 2D profile] "
              f"{'PASS' if abs(bb2.xlen-expected_xlen) < 1e-6 and abs(bb2.ylen-expected_ylen) < 1e-6 else 'MISMATCH: profile extents'}")
        print("[Step 1 - 2D profile] "
              f"{'PASS' if abs(area2-expected_area)/expected_area < 1e-6 else 'MISMATCH: profile area'}")
    
        # --- Step 2: Extrude the face to depth D (along +Z) ---
        result = cq.Workplane("XY").add(face).extrude(D)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = expected_area * D
        print(f"[Step 2 - Extrude] BoundingBox: xlen={bb.xlen:.2f}, ylen={bb.ylen:.2f}, zlen={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: xlen={W:.2f}, ylen={expected_ylen:.2f}, zlen={D:.2f}")
        print(f"[Step 2 - Extrude] Volume={vol:.2f}, expected≈{expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Solids={result.solids().size()}, Faces={result.faces().size()}, Edges={result.edges().size()}")
        print("[Step 2 - Extrude] "
              f"{'PASS' if abs(bb.xlen-W) < 1e-6 and abs(bb.ylen-expected_ylen) < 1e-6 and abs(bb.zlen-D) < 1e-6 else 'MISMATCH: extrude extents'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        bb = result.val().BoundingBox()
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Dimensions
        assert abs(bb.xlen - W) < TOL, f"X length: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - D) < TOL, f"Z length: expected {D}, got {bb.zlen}"
    
        # Placement checks
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - D) < TOL, f"zmax: expected {D}, got {bb.zmax}"
        assert abs(bb.ymin - 0.0) < TOL, f"ymin: expected 0, got {bb.ymin}"
        assert abs(bb.ymax - expected_ylen) < TOL, f"ymax: expected {expected_ylen}, got {bb.ymax}"
        assert abs(bb.xmin + W/2.0) < TOL, f"xmin: expected {-W/2.0}, got {bb.xmin}"
        assert abs(bb.xmax - W/2.0) < TOL, f"xmax: expected { W/2.0}, got {bb.xmax}"
    
        # Volume = area * depth
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        # Face sanity: extruded prism should have >=2 planar faces parallel to XY (top and bottom)
        assert result.faces("|Z").size() >= 2, f"Expected at least 2 faces parallel to XY (|Z), got {result.faces('|Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997040/gpt_generated.stl')
