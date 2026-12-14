import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        side = 40.0
        height = 8.0
    
        wall = 2.0              # side wall thickness
        bottom_thk = 1.5        # bottom thickness (keep material at very bottom)
        top_thk = 1.5           # keep the top intact (ceiling thickness)
    
        # Bottom center boss
        boss1_d = 10.0
        boss1_h = height - 0.8  # slightly less than square height
    
        # Top corner bosses
        boss2_d = 8.0           # slightly smaller than boss1
        boss2_h = height - 1.2  # slightly less than square height
    
        # Boss placement near corners but inside the square perimeter
        corner_offset = side / 2 - (wall + boss2_d / 2 + 1.0)
    
        TOL = 1e-2
    
        # --- Step 1: Create square block (slightly extruded) ---
        result = cq.Workplane("XY").box(side, side, height, centered=True)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = side * side * height
        print(f"[Step 1 - Base block] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected=({side:.2f},{side:.2f},{height:.2f})")
        print(f"[Step 1 - Base block] Volume={vol:.2f} expected={expected_vol:.2f}")
        print(f"[Step 1 - Base block] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base block] {'PASS' if abs(bb.xlen-side)<TOL and abs(bb.ylen-side)<TOL and abs(bb.zlen-height)<TOL else 'MISMATCH: base dims'}")
    
        # --- Step 2: Hollow out interior WITHOUT removing the top ---
        # Cut a rectangular pocket from the bottom going upward into the solid,
        # leaving bottom_thk and top_thk intact.
        inner_side = side - 2 * wall
        pocket_depth = height - bottom_thk - top_thk
        result = (
            result
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .rect(inner_side, inner_side)
            .cutBlind(-pocket_depth)  # IMPORTANT: negative to cut upward into the solid
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_cut = inner_side * inner_side * pocket_depth
        expected_vol2 = expected_vol - expected_cut
        print(f"[Step 2 - Hollow pocket] inner_side={inner_side:.2f}, pocket_depth={pocket_depth:.2f}")
        print(f"[Step 2 - Hollow pocket] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected unchanged=({side:.2f},{side:.2f},{height:.2f})")
        print(f"[Step 2 - Hollow pocket] Volume={vol:.2f} expected~={expected_vol2:.2f}")
        print(f"[Step 2 - Hollow pocket] Planar faces={result.faces('%Plane').size()} (expected > 6 after pocket)")
        print(f"[Step 2 - Hollow pocket] {'PASS' if abs(vol-expected_vol2)/expected_vol2 < 0.02 else 'MISMATCH: pocket cut/volume'}")
    
        # --- Step 3: Bottom centered circular boss, extruded slightly less than square ---
        # Extrude outward from the bottom face (downwards in global Z).
        result = (
            result
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(boss1_d / 2)
            .extrude(boss1_h, combine=True)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        boss1_vol = math.pi * (boss1_d / 2) ** 2 * boss1_h
        expected_vol3 = expected_vol2 + boss1_vol
        print(f"[Step 3 - Bottom boss] boss1_d={boss1_d:.2f}, boss1_h={boss1_h:.2f}")
        print(f"[Step 3 - Bottom boss] BB zlen={bb.zlen:.2f} expected~={height + boss1_h:.2f} (base + downward boss)")
        print(f"[Step 3 - Bottom boss] Volume={vol:.2f} expected~={expected_vol3:.2f}")
        print(f"[Step 3 - Bottom boss] Cyl faces={result.faces('%Cylinder').size()} (expected >= 1)")
        print(f"[Step 3 - Bottom boss] {'PASS' if abs(vol-expected_vol3)/expected_vol3 < 0.03 else 'MISMATCH: bottom boss volume'}")
    
        # --- Step 4: Four top corner circular bosses (symmetric), extruded slightly less than square ---
        pts = [
            ( corner_offset,  corner_offset),
            (-corner_offset,  corner_offset),
            ( corner_offset, -corner_offset),
            (-corner_offset, -corner_offset),
        ]
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .circle(boss2_d / 2)
            .extrude(boss2_h, combine=True)
        )
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        boss2_vol = 4 * math.pi * (boss2_d / 2) ** 2 * boss2_h
        expected_vol4 = expected_vol3 + boss2_vol
        print(f"[Step 4 - Top corner bosses] boss2_d={boss2_d:.2f}, boss2_h={boss2_h:.2f}, corner_offset={corner_offset:.2f}")
        print(f"[Step 4 - Top corner bosses] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f}) expected zlen~={height + boss1_h + boss2_h:.2f}")
        print(f"[Step 4 - Top corner bosses] Volume={vol:.2f} expected~={expected_vol4:.2f}")
        print(f"[Step 4 - Top corner bosses] Cyl faces={result.faces('%Cylinder').size()} (expected >= 5)")
        print(f"[Step 4 - Top corner bosses] {'PASS' if abs(vol-expected_vol4)/expected_vol4 < 0.03 else 'MISMATCH: top bosses volume'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # X/Y should remain the square size (bosses should be within perimeter)
        assert abs(bb.xlen - side) < 0.2, f"Overall X length: expected ~{side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < 0.2, f"Overall Y length: expected ~{side}, got {bb.ylen}"
    
        # Z should include base + bottom boss down + top bosses up
        expected_zlen = height + boss1_h + boss2_h
        assert abs(bb.zlen - expected_zlen) < 0.5, f"Overall Z length: expected ~{expected_zlen}, got {bb.zlen}"
    
        # Volume check: base box - pocket + bosses
        base_vol = side * side * height
        expected_cut = inner_side * inner_side * pocket_depth
        boss1_vol = math.pi * (boss1_d / 2) ** 2 * boss1_h
        boss2_vol = 4 * math.pi * (boss2_d / 2) ** 2 * boss2_h
        expected_total_vol = base_vol - expected_cut + boss1_vol + boss2_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.05, (
            f"Volume: expected ~{expected_total_vol:.2f}, got {actual_vol:.2f}"
        )
    
        # Pocket should have added internal faces: more planar faces than a simple box
        assert result.faces("%Plane").size() > 6, (
            f"Planar faces: expected > 6 after pocket, got {result.faces('%Plane').size()}"
        )
    
        # Bosses create cylindrical faces: 1 bottom + 4 top = 5 cylinders (at least 5 cylindrical faces)
        assert result.faces("%Cylinder").size() >= 5, (
            f"Cylindrical faces: expected >= 5 (5 bosses), got {result.faces('%Cylinder').size()}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00852000/gpt_generated.stl')
