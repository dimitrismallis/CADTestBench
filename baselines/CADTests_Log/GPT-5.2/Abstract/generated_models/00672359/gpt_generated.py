import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def _bb_str(bb):
        return (
            f"xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f} "
            f"(xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}, "
            f"ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}, "
            f"zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f})"
        )
    
    def create_cad() -> cq.Workplane:
        s = 20.0   # square side length
        t = 3.0    # extrusion thickness
    
        # Combined outline (square + attached right triangle on top)
        outline_pts = [
            (-s/2, -s/2),
            ( s/2, -s/2),
            ( s/2,  s/2),
            (-s/2,  3*s/2),
        ]
    
        # --- Step 1: Create 2D closed wire (for inspection) ---
        wire_wp = cq.Workplane("XY").polyline(outline_pts).close().wire()
        wire = wire_wp.val()  # a cadquery Wire
    
        # Build a face from the wire for 2D inspection (Direct API, stable across versions)
        face = cq.Face.makeFromWires(wire)
    
        # --- Debug: Step 1 ---
        bb1 = face.BoundingBox()
        expected_xlen = s
        expected_ylen = 2 * s
        expected_area = s * s + 0.5 * s * s
        print(f"[Step 1 - 2D wire/face] Face BB: {_bb_str(bb1)}")
        print(f"[Step 1 - 2D wire/face] Expected extents: xlen={expected_xlen:.3f}, ylen={expected_ylen:.3f}")
        print(f"[Step 1 - 2D wire/face] Face area: {face.Area():.3f} (expected {expected_area:.3f})")
        print(f"[Step 1 - 2D wire/face] Wire stack size: {wire_wp.size()} (expected: 1)")
        print(
            "[Step 1 - 2D wire/face] PASS/MISMATCH: "
            f"{'PASS' if (abs(bb1.xlen-expected_xlen)<1e-6 and abs(bb1.ylen-expected_ylen)<1e-6 and abs(face.Area()-expected_area)<1e-6) else 'MISMATCH'}"
        )
    
        # --- Step 2: Extrude the sketch ---
        # Recreate the profile as pending wire and extrude (keeps it purely fluent)
        result = cq.Workplane("XY").polyline(outline_pts).close().extrude(t)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        expected_vol = expected_area * t
        print(f"[Step 2 - Extrude] Solid BB: {_bb_str(bb2)}")
        print(f"[Step 2 - Extrude] Expected BB: xlen={s:.3f}, ylen={2*s:.3f}, zlen={t:.3f}")
        print(f"[Step 2 - Extrude] Volume: {solid.Volume():.3f} (expected {expected_vol:.3f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 6)")
        print(
            "[Step 2 - Extrude] PASS/MISMATCH: "
            f"{'PASS' if (abs(bb2.xlen-s)<1e-6 and abs(bb2.ylen-2*s)<1e-6 and abs(bb2.zlen-t)<1e-6) else 'MISMATCH'}"
        )
    
        # --- Final object verification ---
        TOL = 1e-6
    
        bbF = result.val().BoundingBox()
        assert abs(bbF.xlen - s) < TOL, f"Overall X length: expected {s}, got {bbF.xlen}"
        assert abs(bbF.ylen - 2*s) < TOL, f"Overall Y length: expected {2*s}, got {bbF.ylen}"
        assert abs(bbF.zlen - t) < TOL, f"Overall Z length: expected {t}, got {bbF.zlen}"
    
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        # Quadrilateral prism should have 6 planar faces
        n_faces = result.faces().size()
        n_planar = result.faces("%Plane").size()
        assert n_faces == 6, f"Face count: expected 6, got {n_faces}"
        assert n_planar == 6, f"Planar face count: expected 6, got {n_planar}"
    
        # No cylindrical faces expected
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl == 0, f"Cylindrical faces: expected 0, got {n_cyl}"
    
        # Ensure it's a single solid
        n_solids = result.solids().size()
        assert n_solids == 1, f"Solids: expected 1, got {n_solids}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00672359/gpt_generated.stl')
