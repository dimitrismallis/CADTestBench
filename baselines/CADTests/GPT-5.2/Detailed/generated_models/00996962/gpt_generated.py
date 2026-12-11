import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given in prompt, treated as mm by CadQuery) ---
        L = 1.5
        W = 1.37143
        H = 0.078171
    
        slot_len = 0.085714  # along X
        slot_left_from_left_edge = 0.685714  # from plate left edge (x = -L/2)
    
        # Plate reference
        x_left_plate = -L / 2.0
    
        # Slot X positioning from requirement
        x_left_slot = x_left_plate + slot_left_from_left_edge
        x_right_slot = x_left_slot + slot_len
        x_slot_center = (x_left_slot + x_right_slot) / 2.0
    
        # --- Step 1: Base rectangular plate (L x W x H) ---
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Create a cutter solid for the slotted groove and subtract it ---
        # Slot spans full plate height (Z = H) and cuts through the entire plate width (Y = W).
        cutter = (
            cq.Workplane("XY")
            .center(x_slot_center, 0.0)
            .box(slot_len, W * 1.2, H * 1.2, centered=True)  # oversize slightly in Y/Z to guarantee through-cut
        )
        result = base.cut(cutter)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        # Bounding box should still match original plate extents
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Through-slot splits the plate into two solids
        n_solids = result.solids().size()
        assert n_solids == 2, f"Solids: expected 2 (slot splits plate), got {n_solids}"
        solids = result.solids().vals()
    
        # Expected total volume = base - slot volume (slot is slot_len x W x H)
        base_vol = L * W * H
        slot_vol = slot_len * W * H
        expected_total_vol = base_vol - slot_vol
        actual_total_vol = sum(s.Volume() for s in solids)
        assert abs(actual_total_vol - expected_total_vol) / expected_total_vol < 0.01, (
            f"Total volume (sum of solids): expected ~{expected_total_vol}, got {actual_total_vol}"
        )
    
        # All faces planar
        n_faces = result.faces().size()
        n_plane = result.faces("%Plane").size()
        assert n_faces == n_plane, f"Face types: expected all planar, total faces {n_faces}, planar {n_plane}"
    
        # --- Slot position verification via point containment along X ---
        # We probe at y=0, z=0 (mid-plane). Since the slot goes through Y and Z, containment depends only on X.
        def inside_any(pt):
            return any(s.isInside(pt, tolerance=1e-6) for s in solids)
    
        eps = 1e-4
    
        # Points inside the slot (void) should NOT be inside any solid
        assert not inside_any((x_slot_center, 0.0, 0.0)), (
            "Void check: expected slot center point to be outside all solids (in groove), but it was inside."
        )
        assert not inside_any((x_left_slot + eps, 0.0, 0.0)), (
            f"Void check near slot left interior: expected outside solids at x={x_left_slot+eps}, but was inside."
        )
        assert not inside_any((x_right_slot - eps, 0.0, 0.0)), (
            f"Void check near slot right interior: expected outside solids at x={x_right_slot-eps}, but was inside."
        )
    
        # Points just outside the slot edges should be inside material
        assert inside_any((x_left_slot - eps, 0.0, 0.0)), (
            f"Material check just left of slot: expected inside solid at x={x_left_slot-eps}, but was outside."
        )
        assert inside_any((x_right_slot + eps, 0.0, 0.0)), (
            f"Material check just right of slot: expected inside solid at x={x_right_slot+eps}, but was outside."
        )
    
        # Ensure we still have material well to left and right extremes
        assert inside_any((x_left_plate + 0.05, 0.0, 0.0)), (
            "Material check near left side: expected inside solid, but was outside."
        )
        assert inside_any(((-x_left_plate) - 0.05, 0.0, 0.0)), (
            "Material check near right side: expected inside solid, but was outside."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00996962/gpt_generated.stl')
