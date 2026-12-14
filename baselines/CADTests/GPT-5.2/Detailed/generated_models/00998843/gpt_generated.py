import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        base_len = 0.5    # X
        base_wid = 0.75   # Y
        tier_len = 0.5    # X
        tier_wid = 0.35   # Y
        h1 = 0.15
        h2 = 0.15
        hole_d = 0.2
    
        tier_center_y = (base_wid / 2.0) - (tier_wid / 2.0)  # align tier to +Y edge
    
        # --- Step 1: Base block ---
        result = cq.Workplane("XY").rect(base_len, base_wid).extrude(h1)
    
        # --- Step 2: Upper tier at +Y end ---
        result = (
            result
            .faces(">Z").workplane(centerOption="ProjectedOrigin")
            .center(0, tier_center_y)
            .rect(tier_len, tier_wid)
            .extrude(h2)
        )
    
        # --- Step 3: Through-hole at center of upper tier; force cut depth past entire part ---
        # cutBlind uses current workplane normal (+Z) direction; negative distance cuts downward.
        total_h = h1 + h2
        result = (
            result
            .faces(">Z").workplane(centerOption="ProjectedOrigin")
            .center(0, tier_center_y)
            .circle(hole_d / 2.0)
            .cutBlind(-(total_h + 1.0))  # guaranteed through both tiers
        )
    
        # --- Step 4: Center whole model so bounding-box center is at origin ---
        solid = result.val()
        bb = solid.BoundingBox()
        center = ((bb.xmin + bb.xmax) / 2.0, (bb.ymin + bb.ymax) / 2.0, (bb.zmin + bb.zmax) / 2.0)
        result = result.translate((-center[0], -center[1], -center[2]))
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - base_len) < TOL, f"Overall X length: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - base_wid) < TOL, f"Overall Y width: expected {base_wid}, got {bb.ylen}"
        assert abs(bb.zlen - total_h) < TOL, f"Overall Z height: expected {total_h}, got {bb.zlen}"
    
        # Bounding-box center at origin
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"BB center X: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"BB center Y: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs((bb.zmin + bb.zmax) / 2.0) < TOL, f"BB center Z: expected 0, got {(bb.zmin + bb.zmax)/2.0}"
    
        # Stair-step: two upward-facing planar faces
        plus_z_faces = result.faces("+Z").size()
        assert plus_z_faces == 2, f"+Z faces count: expected 2, got {plus_z_faces}"
    
        # Hole cylindrical surface: one cylinder
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        # Hole axis intersection: should hit top and bottom faces
        centered_hole_y = tier_center_y - center[1]
        hits = solid.facesIntersectedByLine((0.0, centered_hole_y, 0.0), (0, 0, 1))
        assert len(hits) == 2, f"Hole axis intersection faces: expected 2, got {len(hits)}"
    
        # Volume check with through-hole through total height
        base_vol = base_len * base_wid * h1
        tier_vol = tier_len * tier_wid * h2
        hole_vol = math.pi * (hole_d / 2.0) ** 2 * total_h
        expected_vol = base_vol + tier_vol - hole_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, (
            f"Volume: expected ~{expected_vol} (base+tier-hole), got {actual_vol}, rel_err={rel_err}"
        )
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00998843/gpt_generated.stl')
