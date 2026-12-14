import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _dbg(label: str, wp: cq.Workplane, expect_dims=None, expect_vol=None):
        print(f"\n[{label}] stack size: {wp.size()}")
        try:
            shp = wp.val()
            bb = shp.BoundingBox()
            print(f"[{label}] BBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
            if expect_dims:
                ex, ey, ez = expect_dims
                ok = (abs(bb.xlen - ex) < 1e-3) and (abs(bb.ylen - ey) < 1e-3) and (abs(bb.zlen - ez) < 1e-3)
                print(f"[{label}] Expected BBox: x={ex:.3f}, y={ey:.3f}, z={ez:.3f}")
                print(f"[{label}] {'PASS' if ok else 'MISMATCH: dims'}")
            # volume only if solid
            try:
                vol = shp.Volume()
                print(f"[{label}] Volume: {vol:.3f}")
                if expect_vol is not None:
                    okv = abs(vol - expect_vol) / (expect_vol if expect_vol != 0 else 1.0) < 5e-3
                    print(f"[{label}] Expected volume: {expect_vol:.3f}")
                    print(f"[{label}] {'PASS' if okv else 'MISMATCH: volume'}")
            except Exception as e:
                print(f"[{label}] Volume: n/a ({type(e).__name__})")
            print(f"[{label}] Faces: {wp.faces().size()}  Edges: {wp.edges().size()}  Solids: {wp.solids().size()}")
        except Exception as e:
            print(f"[{label}] Could not inspect .val(): {type(e).__name__}: {e}")
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        s = 40.0
        r = s / 2.0
        t = 10.0
    
        xL, xR = -s/2.0, s/2.0
        yBot, yTop = -s/2.0, s/2.0
        apex = (0.0, yTop + r)
    
        # --- Step 1: square wire ---
        sq_wire = cq.Workplane("XY").rect(s, s).wire()
        _dbg("Step 1 - Square wire", sq_wire, expect_dims=(s, s, 0.0))
    
        # --- Step 2: combined profile wire (square + semicircle on top) ---
        # Path: bottom-left -> bottom-right -> top-right -> arc to top-left (bulging upward) -> close back to bottom-left
        profile_wire = (
            cq.Workplane("XY")
            .moveTo(xL, yBot)
            .lineTo(xR, yBot)
            .lineTo(xR, yTop)
            .threePointArc(apex, (xL, yTop))
            .close()
            .wire()
        )
        _dbg("Step 2 - Combined profile wire", profile_wire, expect_dims=(s, s + r, 0.0))
    
        # --- Step 3: make face and extrude ---
        profile_face = profile_wire.toPending().extrude(0, combine=False)  # not used; avoid extrude(0)
        # Instead, directly extrude from the closed wire by re-creating as a face via .close() then .extrude(t)
        result = (
            cq.Workplane("XY")
            .moveTo(xL, yBot)
            .lineTo(xR, yBot)
            .lineTo(xR, yTop)
            .threePointArc(apex, (xL, yTop))
            .close()
            .extrude(t)
        )
    
        expected_area = s*s + 0.5*math.pi*r*r
        expected_vol = expected_area * t
        _dbg("Step 3 - Extruded solid", result, expect_dims=(s, s + r, t), expect_vol=expected_vol)
        print(f"[Step 3 - Extruded solid] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert abs(bb.xlen - s) < TOL, f"X size: expected {s}, got {bb.xlen}"
        assert abs(bb.ylen - (s + r)) < TOL, f"Y size: expected {s+r}, got {bb.ylen}"
        assert abs(bb.zlen - t) < TOL, f"Z size: expected {t}, got {bb.zlen}"
    
        vol = solid.Volume()
        assert abs(vol - expected_vol) / expected_vol < 5e-3, f"Volume: expected ~{expected_vol}, got {vol}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - t) < TOL, f"zmax: expected {t}, got {bb.zmax}"
    
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() >= 4, f"Planar faces: expected >=4, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00984488/gpt_generated.stl')
