import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        h = 0.48649
        r_outer = 0.75
        hole_d = 0.243243243243244
        r_hole = hole_d / 2.0
    
        # --- Step 1: Base cylinder (radius 0.75, height 0.48649) ---
        # Make cylinder sit on XY plane (bottom at Z=0)
        base = cq.Workplane("XY").cylinder(h, r_outer, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = math.pi * (r_outer ** 2) * h
        print(f"[Step 1 - Base cylinder] BoundingBox: x={bb1.xlen:.12f}, y={bb1.ylen:.12f}, z={bb1.zlen:.12f}")
        print(f"[Step 1 - Base cylinder] Expected BB: x={2*r_outer:.12f}, y={2*r_outer:.12f}, z={h:.12f}")
        print(f"[Step 1 - Base cylinder] Volume: {vol1:.12f}, expected: {expected_vol1:.12f}")
        print(f"[Step 1 - Base cylinder] Faces: {base.faces().size()} (expected: 3)")
        print(f"[Step 1 - Base cylinder] Cylindrical faces: {base.faces('%Cylinder').size()} (expected: 1)")
        ok1 = (
            abs(bb1.xlen - 2*r_outer) < 1e-6 and
            abs(bb1.ylen - 2*r_outer) < 1e-6 and
            abs(bb1.zlen - h) < 1e-6 and
            abs(vol1 - expected_vol1) / expected_vol1 < 1e-6
        )
        print(f"[Step 1 - Base cylinder] {'PASS' if ok1 else 'MISMATCH: base cylinder geometry off'}")
    
        # --- Step 2: Central through-hole (diameter 0.243243243243244) ---
        result = base.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = expected_vol1 - (math.pi * (r_hole ** 2) * h)
        print(f"[Step 2 - Through hole] BoundingBox: x={bb2.xlen:.12f}, y={bb2.ylen:.12f}, z={bb2.zlen:.12f}")
        print(f"[Step 2 - Through hole] Expected BB unchanged: x={2*r_outer:.12f}, y={2*r_outer:.12f}, z={h:.12f}")
        print(f"[Step 2 - Through hole] Volume: {vol2:.12f}, expected: {expected_vol2:.12f}")
        print(f"[Step 2 - Through hole] Total faces: {result.faces().size()} (expected: 4)")
        print(f"[Step 2 - Through hole] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2)")
        ok2 = (
            abs(bb2.xlen - 2*r_outer) < 1e-6 and
            abs(bb2.ylen - 2*r_outer) < 1e-6 and
            abs(bb2.zlen - h) < 1e-6 and
            abs(vol2 - expected_vol2) / expected_vol2 < 1e-6 and
            result.faces('%Cylinder').size() == 2
        )
        print(f"[Step 2 - Through hole] {'PASS' if ok2 else 'MISMATCH: hole cut or counts off'}")
    
        # --- Step 3: Diagnostic line intersection checks (soft checks) ---
        solid = result.val()
    
        # Line through hole void: should intersect 0 faces (it travels through empty space)
        hits_center = solid.facesIntersectedByLine((0, 0, h / 2.0), (0, 0, 1))
        print(f"[Step 3 - Line probe] Center-axis hits: {len(hits_center)} (expected: 0 due to through-hole void)")
    
        # Line through material ring: pick radius halfway between hole and outer radius
        probe_r = (r_hole + r_outer) / 2.0
        hits_ring = solid.facesIntersectedByLine((probe_r, 0, h / 2.0), (0, 0, 1))
        print(f"[Step 3 - Line probe] Ring-radius hits: {len(hits_ring)} (expected: >=2 for top+bottom faces)")
        print(f"[Step 3 - Line probe] {'PASS' if (len(hits_center) == 0 and len(hits_ring) >= 2) else 'MISMATCH: unexpected line intersection behavior'}")
    
        # --- Final object verification ---
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - 2 * r_outer) < 1e-6, f"X size: expected {2*r_outer}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * r_outer) < 1e-6, f"Y size: expected {2*r_outer}, got {bb.ylen}"
        assert abs(bb.zlen - h) < 1e-6, f"Z size: expected {h}, got {bb.zlen}"
    
        # Volume check (outer cylinder minus inner cylinder)
        expected_vol = math.pi * (r_outer**2 - r_hole**2) * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face-type sanity checks
        assert result.faces("%Cylinder").size() == 2, (
            f"Cylindrical faces: expected 2 (outer+inner), got {result.faces('%Cylinder').size()}"
        )
        assert result.faces("%Plane").size() == 2, (
            f"Planar faces: expected 2 (top+bottom annuli), got {result.faces('%Plane').size()}"
        )
    
        # Through-hole verification via line probes
        hits_center = solid.facesIntersectedByLine((0, 0, h / 2.0), (0, 0, 1))
        assert len(hits_center) == 0, (
            f"Center-axis line should pass through hole void without hitting faces: expected 0, got {len(hits_center)}"
        )
    
        probe_r = (r_hole + r_outer) / 2.0
        hits_ring = solid.facesIntersectedByLine((probe_r, 0, h / 2.0), (0, 0, 1))
        assert len(hits_ring) >= 2, (
            f"Ring-radius line should intersect at least top and bottom faces: expected >=2, got {len(hits_ring)}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00001490/gpt_generated.stl')
