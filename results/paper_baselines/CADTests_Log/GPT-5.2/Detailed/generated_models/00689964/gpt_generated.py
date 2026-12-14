import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        side_len = 0.61859                 # hex side length
        head_h = 0.214286                  # hex head thickness (extrude)
        shank_d = 0.321427                 # circle diameter
        shank_h = 0.75025                  # shank extrude height outward from top of head
    
        R = side_len                       # for a regular hexagon, side length == circumradius
        across_corners = 2 * R
        across_flats = math.sqrt(3) * R    # distance between opposite sides
        shank_r = shank_d / 2.0
    
        # --- Step 1: Hex head sketch + extrude ---
        # polygon(nSides, diameter) where diameter is across corners (circumdiameter = 2R)
        head = cq.Workplane("XY").polygon(6, 2 * R).extrude(head_h)
    
        # --- Debug: Step 1 ---
        head_solid = head.val()
        bb1 = head_solid.BoundingBox()
        vol1 = head_solid.Volume()
        exp_vol1 = (3 * math.sqrt(3) / 2) * (side_len ** 2) * head_h  # hex area * height
        print("[Step 1 - Hex head] BoundingBox (x,y,z): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} "
              f"(expected z={head_h:.6f}, x/y should be {across_corners:.6f} and {across_flats:.6f} in some order)")
        print(f"[Step 1 - Hex head] Volume: {vol1:.9f} (expected ~{exp_vol1:.9f})")
        print(f"[Step 1 - Hex head] Faces: {head.faces().size()} (expected: 8; 6 sides + top + bottom)")
        print(f"[Step 1 - Hex head] Planar faces: {head.faces('%Plane').size()} (expected: 8)")
        pass_dim1 = (abs(bb1.zlen - head_h) < 1e-6) and (
            (abs(bb1.xlen - across_corners) / across_corners < 0.03 and abs(bb1.ylen - across_flats) / across_flats < 0.03) or
            (abs(bb1.ylen - across_corners) / across_corners < 0.03 and abs(bb1.xlen - across_flats) / across_flats < 0.03)
        )
        pass_vol1 = abs(vol1 - exp_vol1) / exp_vol1 < 0.02
        print(f"[Step 1 - Hex head] {'PASS' if (pass_dim1 and pass_vol1) else 'MISMATCH: head dims/volume not as expected'}")
    
        # --- Step 2: Shank circle on top face + extrude outward (fuse) ---
        screw = head.faces(">Z").workplane(centerOption="CenterOfMass").circle(shank_r).extrude(shank_h)
    
        # --- Debug: Step 2 ---
        screw_solid = screw.val()
        bb2 = screw_solid.BoundingBox()
        vol2 = screw_solid.Volume()
        exp_vol2 = exp_vol1 + (math.pi * (shank_r ** 2) * shank_h)
        print("[Step 2 - Add shank] BoundingBox (x,y,z): "
              f"{bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f} "
              f"(expected total z={head_h + shank_h:.6f})")
        print(f"[Step 2 - Add shank] Volume: {vol2:.9f} (expected ~{exp_vol2:.9f})")
        print(f"[Step 2 - Add shank] Total faces: {screw.faces().size()} (sanity check)")
        print(f"[Step 2 - Add shank] Cylindrical faces: {screw.faces('%Cylinder').size()} (expected: 1)")
        pass_dim2 = abs(bb2.zlen - (head_h + shank_h)) < 1e-6
        pass_cyl2 = (screw.faces("%Cylinder").size() == 1)
        pass_vol2 = abs(vol2 - exp_vol2) / exp_vol2 < 0.02
        print(f"[Step 2 - Add shank] {'PASS' if (pass_dim2 and pass_cyl2 and pass_vol2) else 'MISMATCH: shank dims/volume/cylinder face not as expected'}")
    
        # --- Final object verification ---
        TOL = 1e-5
        solid = screw.val()
        bb = solid.BoundingBox()
    
        # Overall height
        assert abs(bb.zlen - (head_h + shank_h)) < TOL, (
            f"Total height: expected {head_h + shank_h}, got {bb.zlen}"
        )
    
        # Overall XY extents should be the hex head extents:
        # One axis equals across-corners (2R) and the other equals across-flats (sqrt(3)R), depending on rotation.
        ok_xy = (
            abs(bb.xlen - across_corners) / across_corners < 0.03 and
            abs(bb.ylen - across_flats) / across_flats < 0.03
        ) or (
            abs(bb.ylen - across_corners) / across_corners < 0.03 and
            abs(bb.xlen - across_flats) / across_flats < 0.03
        )
        assert ok_xy, (
            f"Overall XY sizes should match hex bbox in some order. "
            f"Expected {{across_corners={across_corners}, across_flats={across_flats}}}, got (xlen={bb.xlen}, ylen={bb.ylen})"
        )
    
        # Shank checks
        assert screw.faces("%Cylinder").size() == 1, (
            f"Cylindrical faces: expected 1, got {screw.faces('%Cylinder').size()}"
        )
        assert shank_d < across_flats, (
            f"Shank diameter should be smaller than head across-flats. shank_d={shank_d}, across_flats={across_flats}"
        )
    
        # Volume check (fused head + cylinder)
        expected_volume = exp_vol1 + (math.pi * (shank_r ** 2) * shank_h)
        actual_volume = solid.Volume()
        assert abs(actual_volume - expected_volume) / expected_volume < 0.02, (
            f"Volume: expected ~{expected_volume}, got {actual_volume}"
        )
    
        # Centering / symmetry sanity: COM should be near X=0,Y=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, (
            f"Center of mass XY: expected near (0,0), got ({com.x}, {com.y})"
        )
    
        return screw
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00689964/gpt_generated.stl')
