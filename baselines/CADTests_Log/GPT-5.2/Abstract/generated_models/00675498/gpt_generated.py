import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def _solid_info(wp: cq.Workplane):
        s = wp.val()
        bb = s.BoundingBox()
        return bb, s.Volume(), wp.faces().size(), wp.edges().size(), wp.vertices().size()
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        rect_L = 80.0   # along X
        rect_W = 40.0   # along Y (half of rect_L)
        trap_base_long = rect_W
        trap_base_short = 20.0
        trap_height = 30.0
        thickness = 20.0
        eps = 0.1
    
        # Derived
        x0 = rect_L / 2.0
        bL = trap_base_long
        bS = trap_base_short
        h = trap_height
    
        trap_pts = [
            (x0,     -bL/2.0),
            (x0,     +bL/2.0),
            (x0 + h, +bS/2.0),
            (x0 + h, -bS/2.0),
        ]
    
        expected_trap_area = (bL + bS) / 2.0 * h
        expected_total_area = rect_L * rect_W + expected_trap_area
        exp_xlen = rect_L + h
        exp_ylen = rect_W
        expected_vol_final = expected_total_area * thickness
    
        def make_profile2d() -> cq.Workplane:
            return (
                cq.Workplane("XY")
                .rect(rect_L, rect_W)
                .moveTo(trap_pts[0][0], trap_pts[0][1])
                .lineTo(trap_pts[1][0], trap_pts[1][1])
                .lineTo(trap_pts[2][0], trap_pts[2][1])
                .lineTo(trap_pts[3][0], trap_pts[3][1])
                .close()
            )
    
        # --- Step 1: Rectangle debug solid (eps extrude) ---
        rect_debug = cq.Workplane("XY").rect(rect_L, rect_W).extrude(eps)
    
        # --- Debug: Step 1 ---
        bb1, vol1, f1, e1, v1 = _solid_info(rect_debug)
        expected_vol1 = rect_L * rect_W * eps
        print(f"[Step 1 - Rectangle (eps extrude)] BB xlen={bb1.xlen:.2f}, ylen={bb1.ylen:.2f}, zlen={bb1.zlen:.2f} (expected {rect_L:.2f}, {rect_W:.2f}, {eps:.2f})")
        print(f"[Step 1 - Rectangle (eps extrude)] Volume={vol1:.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Rectangle (eps extrude)] Faces={f1} (expected 6), Edges={e1}, Vertices={v1}")
        print(f"[Step 1 - Rectangle (eps extrude)] PASS? {abs(bb1.xlen-rect_L)<1e-6 and abs(bb1.ylen-rect_W)<1e-6 and abs(bb1.zlen-eps)<1e-6}")
    
        # --- Step 2: Full profile debug solid (eps extrude) ---
        profile_debug = make_profile2d().extrude(eps)
    
        # --- Debug: Step 2 ---
        bb2, vol2, f2, e2, v2 = _solid_info(profile_debug)
        expected_vol2 = expected_total_area * eps
        print(f"[Step 2 - Full profile (eps extrude)] BB xlen={bb2.xlen:.2f}, ylen={bb2.ylen:.2f}, zlen={bb2.zlen:.2f} (expected {exp_xlen:.2f}, {exp_ylen:.2f}, {eps:.2f})")
        print(f"[Step 2 - Full profile (eps extrude)] Volume={vol2:.2f} (expected ~{expected_vol2:.2f})")
        print(f"[Step 2 - Full profile (eps extrude)] Faces={f2}, Edges={e2}, Vertices={v2}")
        print(f"[Step 2 - Full profile (eps extrude)] PASS? {abs(bb2.xlen-exp_xlen)<1e-6 and abs(bb2.ylen-exp_ylen)<1e-6 and abs(bb2.zlen-eps)<1e-6}")
    
        # --- Step 3: Final extrusion (fresh profile) ---
        result = make_profile2d().extrude(thickness)
    
        # --- Debug: Step 3 ---
        bb3, vol3, f3, e3, v3 = _solid_info(result)
        print(f"[Step 3 - Extruded solid] BB xlen={bb3.xlen:.2f}, ylen={bb3.ylen:.2f}, zlen={bb3.zlen:.2f} (expected {exp_xlen:.2f}, {exp_ylen:.2f}, {thickness:.2f})")
        print(f"[Step 3 - Extruded solid] Volume={vol3:.2f} (expected ~{expected_vol_final:.2f})")
        print(f"[Step 3 - Extruded solid] Faces={f3}, Edges={e3}, Vertices={v3}")
        print(f"[Step 3 - Extruded solid] Planar faces={result.faces('%Plane').size()} (expected all planar)")
        print(f"[Step 3 - Extruded solid] PASS? {abs(bb3.xlen-exp_xlen)<1e-6 and abs(bb3.ylen-exp_ylen)<1e-6 and abs(bb3.zlen-thickness)<1e-6}")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        assert abs(bb.xlen - exp_xlen) < TOL, f"X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z length: expected {thickness}, got {bb.zlen}"
    
        assert abs(bb.xmin - (-rect_L/2.0)) < TOL, f"xmin: expected {-rect_L/2.0}, got {bb.xmin}"
        assert abs(bb.xmax - (rect_L/2.0 + h)) < TOL, f"xmax: expected {rect_L/2.0 + h}, got {bb.xmax}"
        assert abs(bb.ymin - (-rect_W/2.0)) < TOL, f"ymin: expected {-rect_W/2.0}, got {bb.ymin}"
        assert abs(bb.ymax - (rect_W/2.0)) < TOL, f"ymax: expected {rect_W/2.0}, got {bb.ymax}"
    
        vol = solid.Volume()
        assert abs(vol - expected_vol_final) / expected_vol_final < 1e-4, (
            f"Volume: expected ~{expected_vol_final}, got {vol}"
        )
    
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Expected all planar faces; planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
        assert result.faces(">Z").size() == 1, f"Top faces: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00675498/gpt_generated.stl')
