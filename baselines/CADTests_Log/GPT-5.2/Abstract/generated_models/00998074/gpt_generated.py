import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-2
    
        # Parameters (mm)
        bulb_r = 10.0
    
        stem_w = 4.0
        stem_h = 28.0  # about 7x width
    
        # Stem placement: to the right of bulb, with bottom roughly aligned at bulb centerline (y=0)
        # Keep a tiny gap so it's "touching" visually but not merged; then add a very small bridge/tab
        gap = 0.15  # small separation between bulb and stem (so not fully merged)
        stem_left = bulb_r + gap
        stem_cx = stem_left + stem_w / 2.0
        stem_cy = bulb_r  # raise stem so its bottom aligns at y=0 (since rect is centered)
        # bottom y = stem_cy - stem_h/2 = bulb_r - stem_h/2; we want bottom at 0 => stem_cy = stem_h/2
        stem_cy = stem_h / 2.0
    
        thickness = 3.0
    
        # Bridge tab dimensions to make one single solid after union (minimal connection)
        tab_w = gap + 0.25  # spans the gap and overlaps both sides slightly
        tab_h = 1.0
        tab_cx = bulb_r + gap / 2.0  # centered between bulb edge and stem left edge
        tab_cy = 0.0 + tab_h / 2.0  # near the bottom contact region
    
        # Hole near top of stem
        hole_d = 2.0
        hole_offset_down_from_top = 4.0
        hole_x = stem_cx
        hole_y = stem_h - hole_offset_down_from_top
    
        # --- Step 1: Create and extrude bulb solid ---
        bulb_solid = cq.Workplane("XY").circle(bulb_r).extrude(thickness)
    
        # --- Debug: Step 1 ---
        bb1 = bulb_solid.val().BoundingBox()
        vol1 = bulb_solid.val().Volume()
        print(f"[Step 1 - Bulb] BB: xlen={bb1.xlen:.2f}, ylen={bb1.ylen:.2f}, zlen={bb1.zlen:.2f} (expected ~{2*bulb_r:.2f},{2*bulb_r:.2f},{thickness:.2f})")
        print(f"[Step 1 - Bulb] Volume: {vol1:.2f} (expected ~{math.pi*bulb_r**2*thickness:.2f})")
        print(f"[Step 1 - Bulb] Solids: {bulb_solid.solids().size()} (expected 1)")
        print(f"[Step 1 - Bulb] PASS/MISMATCH: {'PASS' if bulb_solid.solids().size()==1 and abs(bb1.zlen-thickness)<TOL else 'MISMATCH'}")
    
        # --- Step 2: Create and extrude stem solid (separate, with slight gap) ---
        stem_solid = (
            cq.Workplane("XY")
            .center(stem_cx, stem_cy)
            .rect(stem_w, stem_h)
            .extrude(thickness)
        )
    
        # --- Debug: Step 2 ---
        bb2 = stem_solid.val().BoundingBox()
        vol2 = stem_solid.val().Volume()
        print(f"[Step 2 - Stem] BB: xlen={bb2.xlen:.2f}, ylen={bb2.ylen:.2f}, zlen={bb2.zlen:.2f} (expected ~{stem_w:.2f},{stem_h:.2f},{thickness:.2f})")
        print(f"[Step 2 - Stem] Volume: {vol2:.2f} (expected ~{stem_w*stem_h*thickness:.2f})")
        print(f"[Step 2 - Stem] Solids: {stem_solid.solids().size()} (expected 1)")
        print(f"[Step 2 - Stem] PASS/MISMATCH: {'PASS' if stem_solid.solids().size()==1 and abs(bb2.zlen-thickness)<TOL else 'MISMATCH'}")
    
        # --- Step 3: Create and extrude tiny bridge tab, then union all to one solid ---
        tab_solid = (
            cq.Workplane("XY")
            .center(tab_cx, tab_cy)
            .rect(tab_w, tab_h)
            .extrude(thickness)
        )
    
        combined = bulb_solid.union(stem_solid).union(tab_solid)
    
        # --- Debug: Step 3 ---
        bb3 = combined.val().BoundingBox()
        vol3 = combined.val().Volume()
        print(f"[Step 3 - Union+Tab] BB: xlen={bb3.xlen:.2f}, ylen={bb3.ylen:.2f}, zlen={bb3.zlen:.2f}")
        print(f"[Step 3 - Union+Tab] Volume: {vol3:.2f} (expected > bulb+stem volumes minus overlaps)")
        print(f"[Step 3 - Union+Tab] Solids: {combined.solids().size()} (expected 1)")
        print(f"[Step 3 - Union+Tab] Cyl faces: {combined.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 3 - Union+Tab] PASS/MISMATCH: {'PASS' if combined.solids().size()==1 else 'MISMATCH: still multiple solids'}")
    
        # --- Step 4: Cut hole near top of stem (through) ---
        result = (
            combined
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(hole_x, hole_y)])
            .hole(hole_d)
        )
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        cyl4 = result.faces("%Cylinder").size()
        print(f"[Step 4 - Hole] BB: xlen={bb4.xlen:.2f}, ylen={bb4.ylen:.2f}, zlen={bb4.zlen:.2f} (expected zlen~{thickness:.2f})")
        print(f"[Step 4 - Hole] Volume: {vol4:.2f} (expected < {vol3:.2f})")
        print(f"[Step 4 - Hole] Cylindrical faces: {cyl4} (expected >=1)")
        print(f"[Step 4 - Hole] PASS/MISMATCH: {'PASS' if vol4 < vol3 and cyl4>=1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        final = result
        bb = final.val().BoundingBox()
    
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
        assert abs(bb.zlen - thickness) < TOL, f"Thickness: expected {thickness}, got {bb.zlen}"
    
        # Expect overall extents roughly: X from -R to (R+gap+stem_w)
        expected_xlen_min = 2 * bulb_r + gap + stem_w - 1.0  # allow some slack due to tab overlap
        assert bb.xlen > expected_xlen_min, f"Overall X length: expected > {expected_xlen_min:.2f}, got {bb.xlen:.2f}"
        assert bb.ylen > 2 * bulb_r, f"Overall Y length: expected > {2*bulb_r:.2f}, got {bb.ylen:.2f}"
    
        # Hole should exist
        cyl = final.faces("%Cylinder").size()
        assert cyl >= 1, f"Cylindrical faces: expected >=1 (hole), got {cyl}"
    
        # Removed volume should be close to hole volume
        expected_hole_vol = math.pi * (hole_d / 2.0) ** 2 * thickness
        removed = vol3 - final.val().Volume()
        assert removed > 0, f"Removed volume: expected >0 after hole, got {removed}"
        assert abs(removed - expected_hole_vol) / expected_hole_vol < 0.35, (
            f"Hole removed volume: expected ~{expected_hole_vol:.2f}, got {removed:.2f}"
        )
    
        # Hole location sanity via ray test
        hits = final.val().facesIntersectedByLine((hole_x, hole_y, bb.zmin - 1), (0, 0, 1))
        assert len(hits) >= 2, f"Hole ray test: expected >=2 intersected faces, got {len(hits)}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00998074/gpt_generated.stl')
