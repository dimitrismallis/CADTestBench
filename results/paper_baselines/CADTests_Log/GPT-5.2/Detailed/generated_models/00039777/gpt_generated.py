import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ----------------------------
        # Parameters / given geometry
        # ----------------------------
        height = 0.103604
        length = 0.725228
    
        y_q = length / 4.0 + 0.0155
        pts = [
            (0.0, 0.0),
            (0.725228, 0.0),
            (0.932436, y_q),
            (1.05676, length / 2.0),
            (0.932436, length - y_q),
            (0.725228, length),
            (0.0, length),
        ]
    
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        exp_xlen = max(xs) - min(xs)
        exp_ylen = max(ys) - min(ys)
    
        # ----------------------------
        # Step 1: Build closed wire from points
        # ----------------------------
        wp_wire = cq.Workplane("XY").polyline(pts).close()
        wire = wp_wire.wires().val()
    
        # --- Debug: Step 1 ---
        bb_w = wire.BoundingBox()
        print("[Step 1 - Wire] BoundingBox:",
              f"xlen={bb_w.xlen:.6f} (exp {exp_xlen:.6f}),",
              f"ylen={bb_w.ylen:.6f} (exp {exp_ylen:.6f}),",
              f"zlen={bb_w.zlen:.6f} (exp 0)")
        print(f"[Step 1 - Wire] Edges: {wp_wire.edges().size()} (exp 7)")
        print("[Step 1 - Wire] PASS/MISMATCH:",
              "PASS" if (abs(bb_w.xlen-exp_xlen) < 1e-6 and abs(bb_w.ylen-exp_ylen) < 1e-6 and bb_w.zlen < 1e-6)
              else "MISMATCH: wire bbox not as expected")
    
        # ----------------------------
        # Step 2: Create planar face from wire
        # ----------------------------
        face = cq.Face.makeFromWires(wire)
        wp_face = cq.Workplane("XY").newObject([face])
    
        # --- Debug: Step 2 ---
        bb_f2d = face.BoundingBox()
        print("[Step 2 - Face] BoundingBox:",
              f"xlen={bb_f2d.xlen:.6f} (exp {exp_xlen:.6f}),",
              f"ylen={bb_f2d.ylen:.6f} (exp {exp_ylen:.6f}),",
              f"zlen={bb_f2d.zlen:.6f} (exp 0)")
        print(f"[Step 2 - Face] Area: {face.Area():.6f}")
        print(f"[Step 2 - Face] Faces in WP: {wp_face.faces().size()} (exp 1)")
        print("[Step 2 - Face] PASS/MISMATCH:",
              "PASS" if (wp_face.faces().size() == 1 and bb_f2d.zlen < 1e-6)
              else "MISMATCH: face creation failed/unexpected")
    
        # ----------------------------
        # Step 3: Extrude to height (+Z)
        # ----------------------------
        solid = wp_face.extrude(height)
        solid_shape = solid.val()
    
        # --- Debug: Step 3 ---
        bb_s = solid_shape.BoundingBox()
        expected_vol = face.Area() * height
        print("[Step 3 - Extrude] BoundingBox:",
              f"xlen={bb_s.xlen:.6f} (exp {exp_xlen:.6f}),",
              f"ylen={bb_s.ylen:.6f} (exp {exp_ylen:.6f}),",
              f"zlen={bb_s.zlen:.6f} (exp {height:.6f})")
        print(f"[Step 3 - Extrude] Volume: {solid_shape.Volume():.6f} (exp ~{expected_vol:.6f})")
        print(f"[Step 3 - Extrude] Faces: {solid.faces().size()} (exp 9)")
        print(f"[Step 3 - Extrude] Cylindrical faces: {solid.faces('%Cylinder').size()} (exp 0)")
        print("[Step 3 - Extrude] PASS/MISMATCH:",
              "PASS" if (abs(bb_s.zlen - height) < 1e-6 and solid.faces('%Cylinder').size() == 0)
              else "MISMATCH: extrude thickness or unexpected cylinders")
    
        # ----------------------------
        # Step 4: Translate to min corner at origin (pre-rotation)
        # ----------------------------
        bb0 = solid_shape.BoundingBox()
        translated = solid.translate((-bb0.xmin, -bb0.ymin, -bb0.zmin))
    
        # --- Debug: Step 4 ---
        shp_t = translated.val()
        bb_t = shp_t.BoundingBox()
        print("[Step 4 - Translate] BoundingBox mins:",
              f"xmin={bb_t.xmin:.6f} (exp 0), ymin={bb_t.ymin:.6f} (exp 0), zmin={bb_t.zmin:.6f} (exp 0)")
        print("[Step 4 - Translate] PASS/MISMATCH:",
              "PASS" if (abs(bb_t.xmin) < 1e-6 and abs(bb_t.ymin) < 1e-6 and abs(bb_t.zmin) < 1e-6)
              else "MISMATCH: translation did not move min corner to origin")
    
        # ----------------------------
        # Step 5: Rotate for orientation, then re-translate so mins are again at origin
        # Rotate -90° about X: +Z -> +Y, +Y -> -Z
        # ----------------------------
        rotated = translated.rotate((0, 0, 0), (1, 0, 0), -90)
    
        # --- Debug: Step 5a ---
        shp_r = rotated.val()
        bb_r = shp_r.BoundingBox()
        print("[Step 5a - Rotate] BoundingBox mins:",
              f"xmin={bb_r.xmin:.6f}, ymin={bb_r.ymin:.6f}, zmin={bb_r.zmin:.6f} (note zmin may be negative)")
        print("[Step 5a - Rotate] BoundingBox lens:",
              f"xlen={bb_r.xlen:.6f}, ylen={bb_r.ylen:.6f}, zlen={bb_r.zlen:.6f}")
        print("[Step 5a - Rotate] PASS/MISMATCH:",
              "PASS" if abs(shp_r.Volume() - solid_shape.Volume()) / max(1.0, solid_shape.Volume()) < 1e-9
              else "MISMATCH: volume changed after rotation")
    
        # Re-translate mins to origin
        bb1 = shp_r.BoundingBox()
        oriented = rotated.translate((-bb1.xmin, -bb1.ymin, -bb1.zmin))
    
        # --- Debug: Step 5b ---
        shp_o = oriented.val()
        bb_o = shp_o.BoundingBox()
        print("[Step 5b - Re-translate] BoundingBox mins:",
              f"xmin={bb_o.xmin:.6f} (exp 0), ymin={bb_o.ymin:.6f} (exp 0), zmin={bb_o.zmin:.6f} (exp 0)")
        print("[Step 5b - Re-translate] BoundingBox lens:",
              f"xlen={bb_o.xlen:.6f}, ylen={bb_o.ylen:.6f}, zlen={bb_o.zlen:.6f}")
        print("[Step 5b - Re-translate] PASS/MISMATCH:",
              "PASS" if (abs(bb_o.xmin) < 1e-6 and abs(bb_o.ymin) < 1e-6 and abs(bb_o.zmin) < 1e-6)
              else "MISMATCH: re-translation did not move mins to origin")
    
        result = oriented
    
        # ----------------------------
        # --- Final object verification ---
        # ----------------------------
        TOL = 1e-4
        final = result.val()
        bb = final.BoundingBox()
        vol = final.Volume()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        assert abs(vol - expected_vol) / max(1.0, expected_vol) < 1e-6, (
            f"Volume: expected ~{expected_vol}, got {vol}"
        )
    
        # mins at origin after final re-translate
        assert abs(bb.xmin) < TOL, f"xmin: expected 0, got {bb.xmin}"
        assert abs(bb.ymin) < TOL, f"ymin: expected 0, got {bb.ymin}"
        assert abs(bb.zmin) < TOL, f"zmin: expected 0, got {bb.zmin}"
    
        # dimensions after rotation about X: x preserved, thickness->Y, planar y->Z
        assert abs(bb.xlen - exp_xlen) < TOL, f"xlen: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"ylen (thickness): expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - exp_ylen) < TOL, f"zlen (planar y): expected {exp_ylen}, got {bb.zlen}"
    
        # 7-sided prism => 9 faces
        assert result.faces().size() == 9, f"Face count: expected 9, got {result.faces().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00039777/gpt_generated.stl')
