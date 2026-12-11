import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -------------------------
        # Parameters (mm)
        # -------------------------
        base_len = 80.0   # X direction
        base_ht  = 30.0   # Y direction (height of first step in side profile)
        top_len  = 40.0   # X direction (narrower, centered)
        top_ht   = 20.0   # Y direction (height added for second step)
        extrude_w = 50.0  # Z direction thickness (extrusion distance)
    
        TOL = 1e-3
    
        # -------------------------
        # Step 1: Create connected 2D side profile as a single closed outline (wire)
        #   Base: x=[-base_len/2, base_len/2], y=[0, base_ht]
        #   Top:  x=[-top_len/2,  top_len/2],  y=[base_ht, base_ht+top_ht]
        # -------------------------
        profile = (
            cq.Workplane("XY")
            .moveTo(-base_len / 2, 0)
            .lineTo(base_len / 2, 0)
            .lineTo(base_len / 2, base_ht)
            .lineTo(top_len / 2, base_ht)
            .lineTo(top_len / 2, base_ht + top_ht)
            .lineTo(-top_len / 2, base_ht + top_ht)
            .lineTo(-top_len / 2, base_ht)
            .lineTo(-base_len / 2, base_ht)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.val()
        bb1 = wire.BoundingBox()
        print(f"[Step 1 - 2D profile wire] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - 2D profile wire] Expected extents: x={base_len:.2f}, y={(base_ht+top_ht):.2f}, z~0")
        print(f"[Step 1 - 2D profile wire] Edges: {profile.edges().size()} (expected: 8)")
        print(
            f"[Step 1 - 2D profile wire] "
            f"{'PASS' if abs(bb1.xlen-base_len)<1e-6 and abs(bb1.ylen-(base_ht+top_ht))<1e-6 else 'MISMATCH: profile extents'}"
        )
    
        # -------------------------
        # Step 2: Extrude profile to 3D pedestal (prism)
        # -------------------------
        result = profile.extrude(extrude_w)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        expected_vol = extrude_w * (base_len * base_ht + top_len * top_ht)
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected BB: x={base_len:.2f}, y={(base_ht+top_ht):.2f}, z={extrude_w:.2f}")
        print(f"[Step 2 - Extrude] Volume: {solid.Volume():.2f}, expected: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 10 -> 2 caps + 8 side faces)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 10)")
        print(
            f"[Step 2 - Extrude] "
            f"{'PASS' if abs(bb2.xlen-base_len)<1e-6 and abs(bb2.ylen-(base_ht+top_ht))<1e-6 and abs(bb2.zlen-extrude_w)<1e-6 else 'MISMATCH: extrude BB'}"
        )
    
        # -------------------------
        # --- Final object verification ---
        # -------------------------
        final = result
        s = final.val()
        bb = s.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - base_len) < TOL, f"X size: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - (base_ht + top_ht)) < TOL, f"Y size: expected {base_ht+top_ht}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_w) < TOL, f"Z size: expected {extrude_w}, got {bb.zlen}"
    
        # Placement checks (base sits on y=0, extrude from z=0 to z=extrude_w)
        assert abs(bb.ymin - 0.0) < TOL, f"Y min: expected 0.0, got {bb.ymin}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
    
        # Volume check (area of stepped profile * extrusion width)
        vol = s.Volume()
        assert abs(vol - expected_vol) / expected_vol < 1e-4, f"Volume: expected {expected_vol}, got {vol}"
    
        # Topology sanity checks (prismatic shape from 8-edge outline)
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
        assert final.faces().size() == 10, f"Faces: expected 10, got {final.faces().size()}"
        assert final.faces("%Plane").size() == 10, f"Planar faces: expected 10, got {final.faces('%Plane').size()}"
        assert final.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
    
        # Symmetry check in X (centered about X=0)
        c = s.Center()
        assert abs(c.x) < TOL, f"Center X: expected ~0, got {c.x}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00671873/gpt_generated.stl')
