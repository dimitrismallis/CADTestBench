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
        # Parameters (units as given)
        outer_xy = 0.830095
        outer_h = 0.1703531
    
        pocket_xy = 0.676879
        pocket_depth = 0.105467  # cut from top downward
    
        bottom_boss_d = 0.327945
        bottom_boss_h = 0.105467  # extrude upward into the part from bottom face
    
        corner_boss_d = 0.25606
        corner_boss_h = 0.094448  # extrude upward from top face
    
        # Corner boss placement: "near corner" but still fully on the top face.
        corner_r = corner_boss_d / 2
        max_offset = outer_xy / 2 - corner_r
        corner_offset = 0.30 * outer_xy
        corner_offset = min(corner_offset, max_offset - 1e-6)
    
        # Helpful derived Z locations
        pocket_bottom_z = outer_h - pocket_depth  # pocket goes from z=outer_h down to this
        boss_top_z = bottom_boss_h               # bottom boss goes from z=0 to this
    
        # --- Step 1: Outer square prism (bottom at z=0, top at z=outer_h) ---
        result = cq.Workplane("XY").box(outer_xy, outer_xy, outer_h, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb, s = _bb_info(result)
        expected_vol1 = outer_xy * outer_xy * outer_h
        print("[Step 1 - Outer prism]")
        print(f"  BB (x,y,z) = ({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.7f}) expected ({outer_xy:.6f}, {outer_xy:.6f}, {outer_h:.7f})")
        print(f"  BB zmin={bb.zmin:.6f}, zmax={bb.zmax:.7f} expected zmin=0, zmax={outer_h:.7f}")
        print(f"  Volume={s.Volume():.9f} expected={expected_vol1:.9f}")
        print(f"  Faces={result.faces().size()} expected=6")
        ok1 = (
            abs(bb.xlen - outer_xy) < 1e-6
            and abs(bb.ylen - outer_xy) < 1e-6
            and abs(bb.zmin - 0.0) < 1e-6
            and abs(bb.zmax - outer_h) < 5e-7
            and abs(s.Volume() - expected_vol1) / expected_vol1 < 1e-6
            and result.faces().size() == 6
        )
        print(f"  {'PASS' if ok1 else 'MISMATCH'}")
    
        # --- Step 2: Cut internal pocket (from top face downward) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(pocket_xy, pocket_xy)
            .cutBlind(-pocket_depth)
        )
    
        # --- Debug: Step 2 ---
        bb, s = _bb_info(result)
        pocket_area = pocket_xy * pocket_xy
        expected_vol2 = expected_vol1 - pocket_area * pocket_depth
        print("[Step 2 - Pocket cut]")
        print(f"  Pocket bottom z={pocket_bottom_z:.7f} (outer_h - pocket_depth)")
        print(f"  BB (x,y,z) = ({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.7f}) expected unchanged ({outer_xy:.6f}, {outer_xy:.6f}, {outer_h:.7f})")
        print(f"  Volume={s.Volume():.9f} expected~={expected_vol2:.9f}")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} expected=0")
        ok2 = (
            abs(bb.xlen - outer_xy) < 1e-6
            and abs(bb.ylen - outer_xy) < 1e-6
            and abs(bb.zmin - 0.0) < 1e-6
            and abs(bb.zmax - outer_h) < 5e-7
            and abs(s.Volume() - expected_vol2) / expected_vol2 < 5e-4
            and result.faces("%Cylinder").size() == 0
        )
        print(f"  {'PASS' if ok2 else 'MISMATCH'}")
    
        # --- Step 3: Add centered bottom circular boss (union) ---
        # On the bottom face, workplane +Z points downward; extrude negative to go upward.
        result = (
            result
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(bottom_boss_d / 2)
            .extrude(-bottom_boss_h, combine=True)
        )
    
        # --- Debug: Step 3 ---
        bb, s = _bb_info(result)
        boss_r = bottom_boss_d / 2
        boss_full_vol = math.pi * boss_r**2 * bottom_boss_h
    
        # Overlap with pocket void: if boss extends above pocket bottom, that upper part is inside the pocket air,
        # so it does NOT add volume to the solid.
        overlap_h = max(0.0, boss_top_z - pocket_bottom_z)
        boss_net_add_vol = boss_full_vol - math.pi * boss_r**2 * overlap_h
    
        expected_vol3 = expected_vol2 + boss_net_add_vol
        print("[Step 3 - Bottom boss]")
        print(f"  Boss top z={boss_top_z:.7f}; pocket bottom z={pocket_bottom_z:.7f}; overlap_h={overlap_h:.7f}")
        print(f"  Boss full vol={boss_full_vol:.9f}; boss net add vol={boss_net_add_vol:.9f}")
        print(f"  BB zmin={bb.zmin:.6f}, zmax={bb.zmax:.7f} expected unchanged zmin=0, zmax={outer_h:.7f}")
        print(f"  Volume={s.Volume():.9f} expected~={expected_vol3:.9f}")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} expected at least 1")
        ok3 = (
            abs(bb.zmin - 0.0) < 1e-6
            and abs(bb.zmax - outer_h) < 5e-7
            and abs(s.Volume() - expected_vol3) / expected_vol3 < 1e-3
            and result.faces("%Cylinder").size() >= 1
        )
        print(f"  {'PASS' if ok3 else 'MISMATCH'}")
    
        # --- Step 4: Add four top corner bosses (union) ---
        pts = [
            ( corner_offset,  corner_offset),
            (-corner_offset,  corner_offset),
            (-corner_offset, -corner_offset),
            ( corner_offset, -corner_offset),
        ]
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .circle(corner_boss_d / 2)
            .extrude(corner_boss_h, combine=True)
        )
    
        # --- Debug: Step 4 ---
        bb, s = _bb_info(result)
        corner_r = corner_boss_d / 2
        corner_boss_vol = 4 * math.pi * corner_r**2 * corner_boss_h
        expected_vol4 = expected_vol3 + corner_boss_vol
        expected_zmax = outer_h + corner_boss_h
        print("[Step 4 - Top corner bosses]")
        print(f"  corner_offset used={corner_offset:.6f} (max allowed ~{max_offset:.6f})")
        print(f"  BB zmin={bb.zmin:.6f}, zmax={bb.zmax:.7f} expected zmin=0, zmax={expected_zmax:.7f}")
        print(f"  Volume={s.Volume():.9f} expected~={expected_vol4:.9f}")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} expected at least 5")
        ok4 = (
            abs(bb.xlen - outer_xy) < 1e-6
            and abs(bb.ylen - outer_xy) < 1e-6
            and abs(bb.zmin - 0.0) < 1e-6
            and abs(bb.zmax - expected_zmax) < 5e-7
            and abs(s.Volume() - expected_vol4) / expected_vol4 < 1e-3
            and result.faces("%Cylinder").size() >= 5
        )
        print(f"  {'PASS' if ok4 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 2e-6
        bb, s = _bb_info(result)
    
        # Overall bounding box checks
        assert abs(bb.xlen - outer_xy) < TOL, f"Overall X expected {outer_xy}, got {bb.xlen}"
        assert abs(bb.ylen - outer_xy) < TOL, f"Overall Y expected {outer_xy}, got {bb.ylen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Overall zmin expected 0, got {bb.zmin}"
        assert abs(bb.zmax - (outer_h + corner_boss_h)) < TOL, f"Overall zmax expected {outer_h + corner_boss_h}, got {bb.zmax}"
    
        # One fused solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Cylindrical faces at least 5 (center boss + four corner bosses)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 5, f"Expected >=5 cylindrical faces, got {cyl_faces}"
    
        # Volume (corrected for bottom boss overlapping the pocket void)
        expected_vol1 = outer_xy * outer_xy * outer_h
        expected_vol2 = expected_vol1 - (pocket_xy * pocket_xy * pocket_depth)
    
        boss_r = bottom_boss_d / 2
        boss_full_vol = math.pi * boss_r**2 * bottom_boss_h
        overlap_h = max(0.0, bottom_boss_h - (outer_h - pocket_depth))
        boss_net_add_vol = boss_full_vol - math.pi * boss_r**2 * overlap_h
    
        corner_r = corner_boss_d / 2
        corner_boss_vol = 4 * math.pi * corner_r**2 * corner_boss_h
    
        expected_final_vol = expected_vol2 + boss_net_add_vol + corner_boss_vol
        actual_vol = s.Volume()
        rel_err = abs(actual_vol - expected_final_vol) / expected_final_vol
        assert rel_err < 0.01, f"Volume expected ~{expected_final_vol}, got {actual_vol} (rel err {rel_err:.4f})"
    
        # Pocket existence sanity check along center line
        faces_hit = s.facesIntersectedByLine((0, 0, outer_h - 1e-6), (0, 0, -1))
        assert len(faces_hit) >= 3, f"Expected center line to intersect >=3 faces, got {len(faces_hit)}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00852000/gpt_generated.stl')
