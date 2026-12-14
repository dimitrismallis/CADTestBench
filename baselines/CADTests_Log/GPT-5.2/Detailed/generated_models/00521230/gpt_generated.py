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
        return bb, s
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        cyl_d = 0.02262
        cyl_r = cyl_d / 2.0
        cyl_h = 0.75
    
        hole_d = 0.015476
        hole_r = hole_d / 2.0
    
        # Provided placements interpreted as axial distances from ends
        z_from_top = 0.004167
        z_from_bottom_1 = 0.123228
        z_from_bottom_2 = 0.06399
    
        # Separate bottom holes slightly in Y to avoid coincident geometry
        y_sep = 0.0020
        y1 = +y_sep
        y2 = -y_sep
        y_ok = (abs(y1) + hole_r <= cyl_r + 1e-9) and (abs(y2) + hole_r <= cyl_r + 1e-9)
    
        print(f"[Params] cyl_r={cyl_r:.6f}, hole_r={hole_r:.6f}, y_sep={y_sep:.6f}, y_ok={y_ok}")
        print(f"[Params] axial placements: z_from_top={z_from_top}, z_from_bottom_1={z_from_bottom_1}, z_from_bottom_2={z_from_bottom_2}")
    
        # --- Step 1: Base cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Debug: Step 1 ---
        bb, s = _bb_info(result)
        base_vol = math.pi * (cyl_r ** 2) * cyl_h
        print(f"[Step 1 - Base cylinder] BB xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} "
              f"(expected x=y={cyl_d:.6f}, z={cyl_h:.6f})")
        print(f"[Step 1 - Base cylinder] Volume={s.Volume():.9f} (expected {base_vol:.9f})")
        print(f"[Step 1 - Base cylinder] Faces={result.faces().size()} (expected 3)")
        ok_dim = (abs(bb.xlen - cyl_d) < 1e-4 and abs(bb.ylen - cyl_d) < 1e-4 and abs(bb.zlen - cyl_h) < 1e-4)
        print(f"[Step 1 - Base cylinder] {'PASS' if ok_dim else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut 3 through-holes (along Z) ---
        off_top = -z_from_top
        off_bot1 = -(cyl_h - z_from_bottom_1)
        off_bot2 = -(cyl_h - z_from_bottom_2)
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass", offset=off_top)
            .center(0, 0).hole(hole_d)
        )
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass", offset=off_bot1)
            .center(0, y1).hole(hole_d)
        )
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass", offset=off_bot2)
            .center(0, y2).hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb, s = _bb_info(result)
        circ_edges = result.edges("%Circle").size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Holes] BB xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} (should remain unchanged)")
        print(f"[Step 2 - Holes] Volume={s.Volume():.9f} (base was {base_vol:.9f})")
        print(f"[Step 2 - Holes] Circular edges={circ_edges} (expect >=6; may be >6 if holes break out of side wall)")
        print(f"[Step 2 - Holes] Cylindrical faces={cyl_faces} (expect >=2: outer + at least one hole surface)")
        ok_bb_same = (abs(bb.xlen - cyl_d) < 1e-4 and abs(bb.ylen - cyl_d) < 1e-4 and abs(bb.zlen - cyl_h) < 1e-4)
        ok_circles = (circ_edges >= 6)
        ok_cylfaces = (cyl_faces >= 2)
        print(f"[Step 2 - Holes] {'PASS' if (ok_bb_same and ok_circles and ok_cylfaces) else 'MISMATCH: unexpected topology'}")
    
        # --- Step 3: Rotate and translate for orientation ---
        oriented = result.rotate((0, 0, 0), (0, 1, 0), 90)
        bb_o, _ = _bb_info(oriented)
        oriented = oriented.translate((-bb_o.xmin, -bb_o.ymin, -bb_o.zmin))
    
        # --- Debug: Step 3 ---
        bb, s = _bb_info(oriented)
        print(f"[Step 3 - Orient] BB mins=({bb.xmin:.6f},{bb.ymin:.6f},{bb.zmin:.6f}) (expected ~0,0,0)")
        print(f"[Step 3 - Orient] BB lens xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} "
              f"(expected x={cyl_h:.6f}, y=z={cyl_d:.6f})")
        print(f"[Step 3 - Orient] Volume={s.Volume():.9f}")
        ok_min = (abs(bb.xmin) < 1e-7 and abs(bb.ymin) < 1e-7 and abs(bb.zmin) < 1e-7)
        ok_axis = (abs(bb.xlen - cyl_h) < 1e-4 and abs(bb.ylen - cyl_d) < 1e-4 and abs(bb.zlen - cyl_d) < 1e-4)
        print(f"[Step 3 - Orient] {'PASS' if (ok_min and ok_axis) else 'MISMATCH: orientation/translation off'}")
    
        result = oriented
    
        # --- Final object verification ---
        TOL = 2e-4
        s = result.val()
        bb = s.BoundingBox()
    
        # Overall size after orientation
        assert abs(bb.xlen - cyl_h) < TOL, f"X length: expected {cyl_h}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < TOL, f"Y length: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_d) < TOL, f"Z length: expected {cyl_d}, got {bb.zlen}"
    
        # Translation check
        assert abs(bb.xmin) < 1e-7 and abs(bb.ymin) < 1e-7 and abs(bb.zmin) < 1e-7, (
            f"BB mins: expected ~0, got ({bb.xmin},{bb.ymin},{bb.zmin})"
        )
    
        # Ensure still one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Topological evidence of holes/cuts
        circ_edge_count = result.edges("%Circle").size()
        assert circ_edge_count >= 6, f"Circular edges: expected >=6 for 3 holes, got {circ_edge_count}"
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 2, f"Cylindrical faces: expected >=2 (outer + cut surfaces), got {cyl_face_count}"
    
        # Volume must be reduced but remain positive
        actual_vol = s.Volume()
        assert actual_vol > 0, f"Volume must be >0, got {actual_vol}"
        assert actual_vol < base_vol, f"Volume: expected < base {base_vol}, got {actual_vol}"
        assert actual_vol < base_vol * 0.8, f"Volume: expected substantial reduction (<80% of base). base={base_vol}, actual={actual_vol}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00521230/gpt_generated.stl')
