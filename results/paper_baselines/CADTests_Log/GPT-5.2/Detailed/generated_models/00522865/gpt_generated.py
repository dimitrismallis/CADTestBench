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
        return bb, s.Volume()
    
    def create_cad() -> cq.Workplane:
        # Units are interpreted as mm (CadQuery default), but kept as given "units".
        TOL = 1e-4
    
        # --- Parameters ---
        base_L = 1.5
        base_W = 1.2
        base_H = 0.147638
    
        pocket_L = 0.975
        pocket_W = 0.675
        pocket_D = 0.11811  # depth down from top face
    
        lvl2_L = 1.25274
        lvl2_W = 0.982742
        lvl2_H = 0.041339
    
        lvl3_L = 0.059055
        lvl3_W = 0.11811
        lvl3_H = 0.088583
    
        # placement offsets on the second rectangle:
        # "0.390573 from the end" -> from +X end inward
        # "0.314204 from the side" -> from +Y side inward
        off_from_end = 0.390573
        off_from_side = 0.314204
    
        # Derived centers for the small pads on the top of the 2nd rectangle
        # Center coordinate = (half_length - offset_from_edge - half_feature_length)
        x_center_pos = (lvl2_L / 2.0) - off_from_end - (lvl3_L / 2.0)
        y_center_pos = (lvl2_W / 2.0) - off_from_side - (lvl3_W / 2.0)
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(base_L, base_W, base_H, centered=True)
    
        # --- Debug: Step 1 ---
        bb, vol = _bb_info(result)
        exp_vol = base_L * base_W * base_H
        print(f"[Step 1 - Base] BB (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected=({base_L:.6f},{base_W:.6f},{base_H:.6f})")
        print(f"[Step 1 - Base] Volume={vol:.9f} expected={exp_vol:.9f}")
        print(f"[Step 1 - Base] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base] {'PASS' if (abs(bb.xlen-base_L)<TOL and abs(bb.ylen-base_W)<TOL and abs(bb.zlen-base_H)<TOL) else 'MISMATCH: base dims'}")
    
        # --- Step 2: Cut central rectangular pocket from top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(pocket_L, pocket_W)
            .cutBlind(-pocket_D)
        )
    
        # --- Debug: Step 2 ---
        bb, vol = _bb_info(result)
        exp_vol2 = exp_vol - (pocket_L * pocket_W * pocket_D)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Pocket] BB (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected unchanged base dims")
        print(f"[Step 2 - Pocket] Volume={vol:.9f} expected={exp_vol2:.9f}")
        print(f"[Step 2 - Pocket] Planar faces={result.faces('%Plane').size()} (pocket adds planar faces)")
        print(f"[Step 2 - Pocket] Cyl faces={cyl_faces} expected=0")
        print(f"[Step 2 - Pocket] {'PASS' if abs(vol-exp_vol2) < max(1e-8, abs(exp_vol2)*5e-3) else 'MISMATCH: volume after pocket'}")
    
        # --- Step 3: Add second rectangle on top, centered ---
        lvl2 = cq.Workplane("XY").box(lvl2_L, lvl2_W, lvl2_H, centered=True).translate((0, 0, base_H/2.0 + lvl2_H/2.0))
        result = result.union(lvl2)
    
        # --- Debug: Step 3 ---
        bb, vol = _bb_info(result)
        exp_vol3 = exp_vol2 + (lvl2_L * lvl2_W * lvl2_H)
        exp_zlen3 = base_H + lvl2_H
        print(f"[Step 3 - Level2] BB (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected zlen={exp_zlen3:.6f}")
        print(f"[Step 3 - Level2] Volume={vol:.9f} expected~={exp_vol3:.9f}")
        print(f"[Step 3 - Level2] Faces={result.faces().size()} (union increases faces)")
        print(f"[Step 3 - Level2] {'PASS' if abs(bb.zlen-exp_zlen3)<TOL else 'MISMATCH: overall height after level2'}")
    
        # --- Step 4: Add third rectangle on top of level2 at specified offsets (one side) ---
        z3_center = base_H/2.0 + lvl2_H + lvl3_H/2.0
        pad1 = cq.Workplane("XY").box(lvl3_L, lvl3_W, lvl3_H, centered=True).translate((x_center_pos, y_center_pos, z3_center))
        result = result.union(pad1)
    
        # --- Debug: Step 4 ---
        bb, vol = _bb_info(result)
        exp_vol4 = exp_vol3 + (lvl3_L * lvl3_W * lvl3_H)
        print(f"[Step 4 - Pad1] pad1 center expected=({x_center_pos:.6f},{y_center_pos:.6f},{z3_center:.6f})")
        print(f"[Step 4 - Pad1] Volume={vol:.9f} expected~={exp_vol4:.9f}")
        print(f"[Step 4 - Pad1] Faces={result.faces().size()}")
        print(f"[Step 4 - Pad1] {'PASS' if abs(vol-exp_vol4) < max(1e-8, abs(exp_vol4)*5e-3) else 'MISMATCH: volume after pad1'}")
    
        # --- Step 5: Mirror the third rectangle on the opposite end side (mirror across YZ plane: x -> -x) ---
        pad2 = cq.Workplane("XY").box(lvl3_L, lvl3_W, lvl3_H, centered=True).translate((-x_center_pos, y_center_pos, z3_center))
        result = result.union(pad2)
    
        # --- Debug: Step 5 ---
        bb, vol = _bb_info(result)
        exp_vol5 = exp_vol4 + (lvl3_L * lvl3_W * lvl3_H)
        print(f"[Step 5 - Pad2 Mirror] pad2 center expected=({-x_center_pos:.6f},{y_center_pos:.6f},{z3_center:.6f})")
        print(f"[Step 5 - Pad2 Mirror] Volume={vol:.9f} expected~={exp_vol5:.9f}")
        print(f"[Step 5 - Pad2 Mirror] BB xlen={bb.xlen:.6f} should remain base_L={base_L:.6f} (pads within level2 footprint)")
        print(f"[Step 5 - Pad2 Mirror] {'PASS' if abs(vol-exp_vol5) < max(1e-8, abs(exp_vol5)*5e-3) else 'MISMATCH: volume after pad2'}")
    
        # --- Step 6: Translate entire assembly so base is centered vertically at its half height (base from z=0..base_H) ---
        # Initial base (and entire model) is centered around z=0, so base spans [-base_H/2, +base_H/2].
        # Translate up by base_H/2 to make base span [0, base_H].
        result = result.translate((0, 0, base_H/2.0))
    
        # --- Debug: Step 6 ---
        bb, vol = _bb_info(result)
        exp_zmin = 0.0
        exp_zmax = base_H + lvl2_H + lvl3_H
        print(f"[Step 6 - Translate] BB zmin={bb.zmin:.6f} expected={exp_zmin:.6f}, zmax={bb.zmax:.6f} expected={exp_zmax:.6f}")
        print(f"[Step 6 - Translate] Volume={vol:.9f} (translation should not change)")
        print(f"[Step 6 - Translate] {'PASS' if (abs(bb.zmin-exp_zmin)<TOL and abs(bb.zmax-exp_zmax)<TOL) else 'MISMATCH: translation / z extents'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - base_L) < TOL, f"X length: expected {base_L}, got {bb.xlen}"
        assert abs(bb.ylen - base_W) < TOL, f"Y width: expected {base_W}, got {bb.ylen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0 after translation, got {bb.zmin}"
        expected_zmax = base_H + lvl2_H + lvl3_H
        assert abs(bb.zmax - expected_zmax) < TOL, f"Z max: expected {expected_zmax}, got {bb.zmax}"
        assert abs(bb.zlen - expected_zmax) < TOL, f"Z length: expected {expected_zmax}, got {bb.zlen}"
    
        # Volume check (base - pocket + lvl2 + 2*lvl3)
        expected_vol = (base_L * base_W * base_H) - (pocket_L * pocket_W * pocket_D) + (lvl2_L * lvl2_W * lvl2_H) + 2.0 * (lvl3_L * lvl3_W * lvl3_H)
        actual_vol = solid.Volume()
        # tolerant because booleans may create/merge faces but volume should be very close
        assert abs(actual_vol - expected_vol) / expected_vol < 5e-3, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Ensure there is exactly 1 solid (single fused body)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Pocket sanity: a vertical line through the center should intersect multiple faces due to pocket bottom
        faces_on_centerline = solid.facesIntersectedByLine((0, 0, bb.zmax + 1.0), (0, 0, -1))
        assert len(faces_on_centerline) >= 2, f"Centerline Z intersections: expected >=2, got {len(faces_on_centerline)}"
    
        # Symmetry about YZ plane due to mirrored pads (center of mass X should be ~0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
    
        # Pad placement: check that points at the pad centers (slightly inside) are inside the solid
        # Use points slightly below the pad top surface to avoid being exactly on boundary.
        z_inside_pad = base_H + lvl2_H + lvl3_H - 0.25 * lvl3_H
        p1 = ( x_center_pos,  y_center_pos, z_inside_pad)
        p2 = (-x_center_pos,  y_center_pos, z_inside_pad)
        assert solid.isInside(p1, tolerance=1e-7), f"Pad1 inside check failed at {p1}"
        assert solid.isInside(p2, tolerance=1e-7), f"Pad2 inside check failed at {p2}"
    
        # Also ensure a point where pocket volume should be (near center, below top surface) is NOT inside
        z_inside_pocket_void = base_H - 0.25 * pocket_D
        assert not solid.isInside((0, 0, z_inside_pocket_void), tolerance=1e-7), "Pocket void check failed: point expected outside solid is inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00522865/gpt_generated.stl')
