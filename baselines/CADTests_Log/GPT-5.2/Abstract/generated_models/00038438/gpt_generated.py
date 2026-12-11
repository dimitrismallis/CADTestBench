import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        d1 = 60.0   # rhombus diagonal along X (tip-to-tip)
        d2 = 40.0   # rhombus diagonal along Y (tip-to-tip)
        h = 10.0    # extrusion height along +Z
    
        TOL = 1e-2
    
        # --- Step 1: Create 2D rhombus as a closed wire on XY plane ---
        # Rhombus vertices from diagonals (centered at origin).
        pts = [
            ( d1/2.0, 0.0),
            ( 0.0,    d2/2.0),
            (-d1/2.0, 0.0),
            ( 0.0,   -d2/2.0),
        ]
    
        profile = cq.Workplane("XY").polyline(pts).close()
    
        # --- Debug: Step 1 ---
        # Inspect the pending wire by explicitly selecting the wire and querying its bounding box
        wire_wp = profile.wire()
        wire = wire_wp.val()
        bb1 = wire.BoundingBox()
        expected_area = (d1 * d2) / 2.0
        print(f"[Step 1 - Rhombus wire] Wire BB: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} (expected {d1:.2f}, {d2:.2f}, ~0)")
        print(f"[Step 1 - Rhombus wire] Wires selected: {wire_wp.size()} (expected 1)")
        print(f"[Step 1 - Rhombus wire] Edges in wire: {wire_wp.edges().size()} (expected 4)")
        print(f"[Step 1 - Rhombus wire] Expected rhombus area (for later volume calc): {expected_area:.2f}")
        print(f"[Step 1 - Rhombus wire] {'PASS' if (abs(bb1.xlen-d1)<0.05 and abs(bb1.ylen-d2)<0.05 and wire_wp.edges().size()==4) else 'MISMATCH: wire dims/edgecount wrong'}")
    
        # --- Step 2: Extrude the rhombus to final height ---
        result = profile.extrude(h)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        actual_vol = solid.Volume()
        expected_vol = expected_area * h
        print(f"[Step 2 - Extrude] BB: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected {d1:.2f}, {d2:.2f}, {h:.2f})")
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.2f} (expected ~{expected_vol:.2f})")
        print(f"[Step 2 - Extrude] Solids: {result.solids().size()} (expected 1)")
        print(f"[Step 2 - Extrude] Faces total: {result.faces().size()} (expected 6)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected 6)")
        print(f"[Step 2 - Extrude] {'PASS' if (abs(bb2.xlen-d1)<0.05 and abs(bb2.ylen-d2)<0.05 and abs(bb2.zlen-h)<0.05) else 'MISMATCH: extrude dimensions wrong'}")
    
        # --- Final object verification ---
        bb = solid.BoundingBox()
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        assert abs(bb.xlen - d1) < TOL, f"Overall X size: expected {d1}, got {bb.xlen}"
        assert abs(bb.ylen - d2) < TOL, f"Overall Y size: expected {d2}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Overall Z size: expected {h}, got {bb.zlen}"
    
        # For an extruded 4-edge polygon: 6 planar faces (top/bottom + 4 sides)
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check (within 1%)
        expected_vol = expected_area * h
        rel_err = abs(solid.Volume() - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol:.3f}, got {solid.Volume():.3f} (rel err {rel_err:.4f})"
    
        # Center should be at origin in X/Y; Z center at h/2 (since extrusion goes +Z from XY plane)
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected ~0, got {c.x}"
        assert abs(c.y) < TOL, f"Center Y: expected ~0, got {c.y}"
        assert abs(c.z - h/2.0) < TOL, f"Center Z: expected {h/2.0}, got {c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00038438/gpt_generated.stl')
