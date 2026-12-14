import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_info(shape: cq.Shape) -> str:
        bb = shape.BoundingBox()
        return f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}, xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}"
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as provided; CadQuery default is mm but we keep "units" consistent) ---
        outer_len = 1.5
        outer_wid = 1.5
        pad = 0.17649
        height = 0.00265
    
        inner_len = outer_len - 2 * pad
        inner_wid = outer_wid - 2 * pad
    
        # --- Step 1: Outer square plate extruded ---
        result = cq.Workplane("XY").rect(outer_len, outer_wid).extrude(height)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = outer_len * outer_wid * height
        print("[Step 1 - Outer plate] BB:", _bb_info(s1))
        print(f"[Step 1 - Outer plate] Volume={s1.Volume():.9f}, expected={expected_vol1:.9f}")
        print(f"[Step 1 - Outer plate] Faces={result.faces().size()}, expected=6")
        print(
            "[Step 1 - Outer plate] "
            + (
                "PASS"
                if (abs(bb1.xlen - outer_len) < 1e-6 and abs(bb1.ylen - outer_wid) < 1e-6 and abs(bb1.zlen - height) < 1e-6)
                else "MISMATCH: outer dimensions/thickness"
            )
        )
    
        # --- Step 2: Cut inner square opening (frame) ---
        # Cut-through-all is safe here because the part is very thin.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").rect(inner_len, inner_wid).cutThruAll()
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = (outer_len * outer_wid - inner_len * inner_wid) * height
        print("[Step 2 - Inner cutout] BB:", _bb_info(s2))
        print(f"[Step 2 - Inner cutout] Volume={s2.Volume():.9f}, expected~={expected_vol2:.9f}")
        print(f"[Step 2 - Inner cutout] Faces={result.faces().size()} (expect >= 10 for a rectangular through-cut frame)")
        print(
            "[Step 2 - Inner cutout] "
            + (
                "PASS"
                if (abs(bb2.xlen - outer_len) < 1e-6 and abs(bb2.ylen - outer_wid) < 1e-6 and abs(bb2.zlen - height) < 1e-6)
                else "MISMATCH: overall BB changed unexpectedly"
            )
        )
        # A quick feature sanity check: should have at least one internal vertical face (planar, perpendicular to Z)
        inner_vertical_faces = result.faces("%Plane").faces("#Z").size()
        print(f"[Step 2 - Inner cutout] Planar faces perpendicular to Z (side walls) count={inner_vertical_faces} (expected >= 4)")
    
        # --- Final object verification ---
        TOL = 1e-6
        bb = result.val().BoundingBox()
    
        # Overall size & thickness
        assert abs(bb.xlen - outer_len) < TOL, f"Overall X length: expected {outer_len}, got {bb.xlen}"
        assert abs(bb.ylen - outer_wid) < TOL, f"Overall Y width: expected {outer_wid}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z height: expected {height}, got {bb.zlen}"
    
        # Inner size sanity (must be positive)
        assert inner_len > 0 and inner_wid > 0, f"Inner opening must be positive; got inner_len={inner_len}, inner_wid={inner_wid}"
    
        # Centered about origin (since we built on XY with centered rects and extruded +Z)
        c = result.val().CenterOfBoundBox()
        assert abs(c.x) < 1e-9 and abs(c.y) < 1e-9, f"Frame should be centered in X/Y; bbox center={c}"
        assert abs(c.z - height / 2) < TOL, f"Z center should be at height/2={height/2}; got {c.z}"
    
        # Volume check (outer minus inner) within a small relative tolerance for OCCT numeric differences
        vol = result.val().Volume()
        expected_vol = (outer_len * outer_wid - inner_len * inner_wid) * height
        rel_err = abs(vol - expected_vol) / expected_vol if expected_vol != 0 else abs(vol - expected_vol)
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol}, got {vol} (rel err {rel_err})"
    
        # Top/bottom planar faces should exist
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # There should be at least 8 vertical planar faces (4 outer + 4 inner)
        vertical_planar = result.faces("%Plane").faces("#Z").size()
        assert vertical_planar >= 8, f"Vertical planar faces: expected >= 8 (4 outer + 4 inner), got {vertical_planar}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00038614/gpt_generated.stl')
