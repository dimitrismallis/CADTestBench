import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def _bb(shape):
        return shape.BoundingBox()
    
    def create_cad() -> cq.Workplane:
        side = 0.86802
        r = side / 2.0
        h = 0.152284
    
        expected_y = side + r
        expected_vol = (side * side * h) + (0.5 * math.pi * r * r * h)
    
        def build_profile() -> cq.Workplane:
            # One continuous closed outline: square with semicircle attached on top edge
            return (
                cq.Workplane("XY")
                .moveTo(-side/2.0, -side/2.0)     # bottom-left
                .lineTo( side/2.0, -side/2.0)     # bottom-right
                .lineTo( side/2.0,  side/2.0)     # top-right (arc start)
                .threePointArc((0.0, side/2.0 + r), (-side/2.0, side/2.0))  # arc to top-left
                .lineTo(-side/2.0, -side/2.0)     # left edge down
                .close()
            )
    
        # --- Step 1: Square wire (reference check only) ---
        sq = cq.Workplane("XY").rect(side, side)
    
        # --- Debug: Step 1 ---
        sq_wire = sq.val()
        bb1 = _bb(sq_wire)
        print(f"[Step 1 - Square wire] BoundingBox: xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f} (expected x={side}, y={side}, z~0)")
        print(f"[Step 1 - Square wire] Edges: {sq.edges().size()} (expected: 4)")
        print(f"[Step 1 - Square wire] {'PASS' if abs(bb1.xlen-side) < 1e-5 and abs(bb1.ylen-side) < 1e-5 else 'MISMATCH: square dimensions'}")
    
        # --- Step 2: Build combined profile and debug via tiny extrude ---
        profile_dbg = build_profile()
        dbg_thk = 1e-4
        dbg_solid = profile_dbg.extrude(dbg_thk)
        bb2 = _bb(dbg_solid.val())
        print(f"[Step 2 - Combined profile (debug tiny extrude)] BoundingBox: xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f} (expected x={side}, y={expected_y}, z={dbg_thk})")
        print(f"[Step 2 - Combined profile (debug tiny extrude)] Cylindrical faces: {dbg_solid.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 2 - Combined profile (debug tiny extrude)] {'PASS' if abs(bb2.xlen-side) < 1e-5 and abs(bb2.ylen-expected_y) < 1e-5 else 'MISMATCH: combined profile extents'}")
    
        # --- Step 3: Rebuild profile (fresh pending wires) and extrude to final height ---
        profile = build_profile()
        result = profile.extrude(h)
    
        # --- Debug: Step 3 ---
        solid = result.val()
        bb3 = _bb(solid)
        vol3 = solid.Volume()
        print(f"[Step 3 - Extruded solid] BoundingBox: xlen={bb3.xlen:.6f}, ylen={bb3.ylen:.6f}, zlen={bb3.zlen:.6f} (expected x={side}, y={expected_y}, z={h})")
        print(f"[Step 3 - Extruded solid] Volume: {vol3:.9f} (expected ~{expected_vol:.9f})")
        print(f"[Step 3 - Extruded solid] Faces: {result.faces().size()} (info)")
        print(f"[Step 3 - Extruded solid] Planar faces: {result.faces('%Plane').size()} (info)")
        print(f"[Step 3 - Extruded solid] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 3 - Extruded solid] {'PASS' if abs(bb3.xlen-side) < 1e-5 and abs(bb3.ylen-expected_y) < 1e-5 and abs(bb3.zlen-h) < 1e-5 else 'MISMATCH: final extents'}")
    
        # --- Final object verification ---
        TOL = 1e-5
        bbF = result.val().BoundingBox()
        assert abs(bbF.xlen - side) < TOL, f"Overall X size: expected {side}, got {bbF.xlen}"
        assert abs(bbF.ylen - expected_y) < TOL, f"Overall Y size: expected {expected_y}, got {bbF.ylen}"
        assert abs(bbF.zlen - h) < TOL, f"Overall Z size: expected {h}, got {bbF.zlen}"
    
        assert abs(bbF.zmin - 0.0) < TOL, f"Z min: expected 0, got {bbF.zmin}"
        assert abs(bbF.zmax - h) < TOL, f"Z max: expected {h}, got {bbF.zmax}"
    
        actual_vol = result.val().Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        cx = result.val().CenterOfBoundBox().x
        assert abs(cx - 0.0) < 1e-6, f"Center X: expected 0, got {cx}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00984488/gpt_generated.stl')
