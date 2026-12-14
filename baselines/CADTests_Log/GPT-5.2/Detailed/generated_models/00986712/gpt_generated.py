import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_info(wp: cq.Workplane):
        s = wp.val()
        bb = s.BoundingBox()
        return bb, s.Volume()
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 0.875
        W = 0.15
        requested_fillet_r = 0.25
        H = 1.5
    
        hole_d = 0.3
        pad = -0.639071  # applied during hole creation (interpreted as shrinking spacing along length)
    
        TOL = 1e-3
    
        # Clamp fillet radius to feasible geometry (W is tiny)
        max_r = 0.499 * min(W / 2.0, L / 2.0)
        fillet_r = min(requested_fillet_r, max_r)
    
        # --- Step 1: Extrude a plain rectangle to height ---
        base = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        bb1, vol1 = _bb_info(base)
        print("[Step 1 - Base extruded rectangle]")
        print(f"  BoundingBox (xlen, ylen, zlen): ({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  Volume: {vol1:.6f} expected {L*W*H:.6f}")
        print(f"  Faces: {base.faces().size()} expected 6")
        print(f"  Solids: {base.solids().size()} expected 1")
        print(f"  PASS/MISMATCH: {'PASS' if abs(bb1.xlen-L)<1e-6 and abs(bb1.ylen-W)<1e-6 and abs(bb1.zlen-H)<1e-6 and base.faces().size()==6 and base.solids().size()==1 else 'MISMATCH'}")
    
        # --- Step 2: Fillet two corners on the same long edge (+Y edge) ---
        filleted = (
            base
            .edges("|Z")
            .edges(">Y")
            .edges(">X or <X")
            .fillet(fillet_r)
        )
    
        # --- Debug: Step 2 ---
        bb2, vol2 = _bb_info(filleted)
        print("[Step 2 - Fillet two +Y corners]")
        print(f"  Requested fillet_r={requested_fillet_r:.6f}, clamped fillet_r={fillet_r:.6f}, max feasible ~{max_r:.6f}")
        print(f"  BoundingBox (xlen, ylen, zlen): ({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) expected unchanged ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  Volume: {vol2:.6f} should be less than Step 1 ({vol1:.6f})")
        print(f"  Solids: {filleted.solids().size()} expected 1")
        cyl_faces2 = filleted.faces("%Cylinder").size()
        print(f"  Cylindrical faces: {cyl_faces2} expected 2 (two corner fillets)")
        print(f"  Faces: {filleted.faces().size()} expected > 6")
        print(f"  PASS/MISMATCH: {'PASS' if abs(bb2.xlen-L)<1e-6 and abs(bb2.ylen-W)<1e-6 and abs(bb2.zlen-H)<1e-6 and vol2 < vol1 and cyl_faces2==2 and filleted.solids().size()==1 else 'MISMATCH'}")
    
        # --- Step 3: Create a cutting tool (two cylinders) and cut holes ---
        # Apply pad to shrink X span for hole positions; keep holes on +Y side with inset.
        hole_span_x = max(0.02, L + pad)
        y_inset = min(W * 0.25, 0.02)
        hole_y = (W / 2) - y_inset
    
        # Build cutters as separate workplane, then cut from main body
        cutters = (
            cq.Workplane("XY")
            .pushPoints([(-hole_span_x / 2, hole_y), (hole_span_x / 2, hole_y)])
            .circle(hole_d / 2.0)
            .extrude(H)  # full height; will cut through
        )
    
        with_holes = filleted.cut(cutters)
    
        # --- Debug: Step 3 ---
        bb3, vol3 = _bb_info(with_holes)
        print("[Step 3 - Cut two through-holes]")
        print(f"  Hole span X (L+pad, clamped): {hole_span_x:.6f} from L={L} pad={pad}")
        print(f"  Hole Y location near +Y: {hole_y:.6f} (W/2={W/2:.6f}, inset={y_inset:.6f})")
        print(f"  BoundingBox (xlen, ylen, zlen): ({bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}) expected unchanged ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  Volume: {vol3:.6f} should be less than Step 2 ({vol2:.6f})")
        print(f"  Solids: {with_holes.solids().size()} expected 1")
        cyl_faces3 = with_holes.faces("%Cylinder").size()
        print(f"  Cylindrical faces: {cyl_faces3} expected 4 (2 fillets + 2 holes)")
        print(f"  PASS/MISMATCH: {'PASS' if abs(bb3.xlen-L)<1e-6 and abs(bb3.ylen-W)<1e-6 and abs(bb3.zlen-H)<1e-6 and vol3 < vol2 and with_holes.solids().size()==1 and cyl_faces3==4 else 'MISMATCH'}")
    
        # --- Final object verification ---
        final = with_holes
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Size
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Solid count
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
    
        # Face sanity
        assert final.faces(">Z").size() == 1, f"Top face count: expected 1, got {final.faces('>Z').size()}"
        assert final.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {final.faces('<Z').size()}"
    
        # Cylindrical faces: 2 fillets + 2 hole walls
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces == 4, f"Cylindrical faces total: expected 4 (2 fillets + 2 holes), got {cyl_faces}"
    
        # Volume checks
        v_base = base.val().Volume()
        v_filleted = filleted.val().Volume()
        v_final = solid.Volume()
        assert v_filleted < v_base, f"Fillet should reduce volume: base={v_base}, filleted={v_filleted}"
        assert v_final < v_filleted, f"Holes should reduce volume: filleted={v_filleted}, final={v_final}"
    
        expected_hole_vol = 2 * math.pi * (hole_d / 2) ** 2 * H
        removed = v_filleted - v_final
        assert removed > 0.5 * expected_hole_vol, f"Removed volume too small: expected >{0.5*expected_hole_vol}, got {removed}"
        assert removed < 1.5 * expected_hole_vol, f"Removed volume too large: expected <{1.5*expected_hole_vol}, got {removed}"
    
        # Hole presence probes (from above, downwards)
        probe1 = solid.facesIntersectedByLine((-hole_span_x/2, hole_y, bb.zmax + 0.1), (0, 0, -1))
        probe2 = solid.facesIntersectedByLine(( hole_span_x/2, hole_y, bb.zmax + 0.1), (0, 0, -1))
        assert len(probe1) >= 2, f"Hole probe 1: expected >=2 intersected faces, got {len(probe1)}"
        assert len(probe2) >= 2, f"Hole probe 2: expected >=2 intersected faces, got {len(probe2)}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00986712/gpt_generated.stl')
