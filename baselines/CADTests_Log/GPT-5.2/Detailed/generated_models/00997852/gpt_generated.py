import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units are treated as mm (CadQuery default), but we keep the given values as-is.
        L1 = 1.5
        W1 = 0.153061
        H1 = 0.918367
    
        L2 = 1.43878
        W2 = 0.841837  # interpreted as the smaller rectangle "width" on the top face
        H2 = 0.229592  # extrude height for second tier
    
        TOL = 1e-4
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L1, W1, H1, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = L1 * W1 * H1
        print(f"[Step 1 - Base box] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Base box] Expected BB:   x={L1:.6f}, y={W1:.6f}, z={H1:.6f}")
        print(f"[Step 1 - Base box] Volume: {vol1:.9f}, expected {expected_vol1:.9f}")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base box] {'PASS' if (abs(bb1.xlen-L1)<TOL and abs(bb1.ylen-W1)<TOL and abs(bb1.zlen-H1)<TOL) else 'MISMATCH: base dimensions'}")
    
        # --- Step 2: Upper tier rectangle on top face, centered, extrude upward ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(L2, W2)
            .extrude(H2, combine=True)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_vol_total = expected_vol1 + (L2 * W2 * H2)
        expected_x = max(L1, L2)
        expected_y = max(W1, W2)
        expected_z = H1 + H2
        print(f"[Step 2 - Upper tier] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Upper tier] Expected BB:   x={expected_x:.6f}, y={expected_y:.6f}, z={expected_z:.6f}")
        print(f"[Step 2 - Upper tier] Volume: {vol2:.9f}, expected {expected_vol_total:.9f}")
        print(f"[Step 2 - Upper tier] Faces total: {result.faces().size()} (expected >= 6)")
        print(f"[Step 2 - Upper tier] Planar faces: {result.faces('%Plane').size()} (expected > 0)")
        print(f"[Step 2 - Upper tier] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 0)")
        pass_dims = (abs(bb2.xlen-expected_x)<TOL and abs(bb2.ylen-expected_y)<TOL and abs(bb2.zlen-expected_z)<TOL)
        pass_vol = abs(vol2 - expected_vol_total) / expected_vol_total < 1e-3
        print(f"[Step 2 - Upper tier] {'PASS' if (pass_dims and pass_vol) else 'MISMATCH: tier dims/volume'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X len: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y len: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z len: expected {expected_z}, got {bb.zlen}"
    
        # Placement: centered about origin in X/Y; bottom at -H1/2, top at H1/2+H2
        assert abs((bb.xmin + bb.xmax) * 0.5) < TOL, f"Center X: expected 0, got {(bb.xmin+bb.xmax)*0.5}"
        assert abs((bb.ymin + bb.ymax) * 0.5) < TOL, f"Center Y: expected 0, got {(bb.ymin+bb.ymax)*0.5}"
        assert abs(bb.zmin - (-H1/2)) < TOL, f"Z min: expected {-H1/2}, got {bb.zmin}"
        assert abs(bb.zmax - (H1/2 + H2)) < TOL, f"Z max: expected {H1/2 + H2}, got {bb.zmax}"
    
        # Volume check (simple union of two non-overlapping prisms in Z)
        expected_vol = expected_vol_total
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Feature sanity checks
        assert result.faces("%Plane").size() > 0, f"Planar faces: expected >0, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997852/gpt_generated.stl')
