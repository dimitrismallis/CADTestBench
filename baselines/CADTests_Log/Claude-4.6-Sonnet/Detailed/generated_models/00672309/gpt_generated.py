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
        # --- Parameters ---
        cyl_height = 0.6
        cyl_diameter = 1.498046
        cyl_radius = cyl_diameter / 2  # 0.749023
    
        hole_diameter = 0.748126
        hole_radius = hole_diameter / 2  # 0.374063
    
        chan_length = 0.188827       # radial extent of channel
        chan_width = cyl_diameter / 2  # 0.749023
        chan_depth = cyl_height       # 0.6
        chan_padding = 0.142454       # overlap/padding from cylinder edge
    
        # Channel box: inner face at (cyl_radius - chan_padding) from center
        # outer face at (cyl_radius - chan_padding + chan_length) from center
        # center_x = (cyl_radius - chan_padding) + chan_length/2
        chan_inner_x = cyl_radius - chan_padding  # 0.606569
        chan_outer_x = chan_inner_x + chan_length  # 0.795396
        chan_center_x = (chan_inner_x + chan_outer_x) / 2  # 0.700983
    
        print(f"[Params] cyl_radius={cyl_radius:.6f}, hole_radius={hole_radius:.6f}")
        print(f"[Params] chan_width={chan_width:.6f}, chan_length={chan_length:.6f}")
        print(f"[Params] chan_inner_x={chan_inner_x:.6f}, chan_outer_x={chan_outer_x:.6f}")
        print(f"[Params] chan_center_x={chan_center_x:.6f}")
    
        # --- Step 1: Create base cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        print(f"\n[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Cylinder] Expected: x={cyl_diameter:.4f}, y={cyl_diameter:.4f}, z={cyl_height:.4f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Cylinder] Faces: {result.faces().size()}")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb.xlen - cyl_diameter) < 0.01 and abs(bb.zlen - cyl_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut central hole through cylinder ---
        result = result.faces(">Z").workplane().hole(hole_diameter)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height - math.pi * hole_radius**2 * cyl_height
        print(f"\n[Step 2 - Hole] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Hole] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Hole] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2)")
        print(f"[Step 2 - Hole] {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Create and union the rectangular channel ---
        # Channel is a box: length=chan_length (radial), width=chan_width, depth=chan_depth
        # Centered at (chan_center_x, 0, 0) in world coordinates
        channel = (
            cq.Workplane("XY")
            .box(chan_length, chan_width, chan_depth,
                 centered=(True, True, True))
            .translate((chan_center_x, 0, 0))
        )
    
        # --- Debug: Step 3 channel ---
        bb_ch = channel.val().BoundingBox()
        print(f"\n[Step 3 - Channel box] BoundingBox: x=[{bb_ch.xmin:.4f}, {bb_ch.xmax:.4f}], y=[{bb_ch.ymin:.4f}, {bb_ch.ymax:.4f}], z=[{bb_ch.zmin:.4f}, {bb_ch.zmax:.4f}]")
        print(f"[Step 3 - Channel box] xlen={bb_ch.xlen:.4f} (expected {chan_length:.4f}), ylen={bb_ch.ylen:.4f} (expected {chan_width:.4f}), zlen={bb_ch.zlen:.4f} (expected {chan_depth:.4f})")
        print(f"[Step 3 - Channel box] {'PASS' if abs(bb_ch.xlen - chan_length) < 0.01 and abs(bb_ch.ylen - chan_width) < 0.01 else 'MISMATCH'}")
    
        # Union channel with cylinder+hole
        result = result.union(channel)
    
        # --- Debug: Step 3 union ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"\n[Step 3 - Union] BoundingBox: x=[{bb.xmin:.4f}, {bb.xmax:.4f}], y=[{bb.ymin:.4f}, {bb.ymax:.4f}], z=[{bb.zmin:.4f}, {bb.zmax:.4f}]")
        print(f"[Step 3 - Union] xlen={bb.xlen:.4f}, ylen={bb.ylen:.4f}, zlen={bb.zlen:.4f}")
        print(f"[Step 3 - Union] Volume: {vol:.6f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        # The union should extend beyond the cylinder in +X direction
        print(f"[Step 3 - Union] xmax={bb.xmax:.4f} (expected ~{chan_outer_x:.4f})")
        print(f"[Step 3 - Union] {'PASS' if bb.xmax > cyl_radius else 'MISMATCH: channel not extending beyond cylinder'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box checks
        # X: from -cyl_radius to chan_outer_x
        expected_xmin = -cyl_radius
        expected_xmax = chan_outer_x
        expected_ymin = -cyl_radius
        expected_ymax = cyl_radius
        expected_zmin = -cyl_height / 2
        expected_zmax = cyl_height / 2
    
        print(f"\n[Final] BoundingBox: x=[{bb.xmin:.4f},{bb.xmax:.4f}], y=[{bb.ymin:.4f},{bb.ymax:.4f}], z=[{bb.zmin:.4f},{bb.zmax:.4f}]")
        print(f"[Final] Volume: {vol:.6f}")
    
        assert abs(bb.xmin - expected_xmin) < TOL, f"xmin: expected {expected_xmin:.4f}, got {bb.xmin:.4f}"
        assert abs(bb.xmax - expected_xmax) < TOL, f"xmax: expected {expected_xmax:.4f}, got {bb.xmax:.4f}"
        assert abs(bb.ymin - expected_ymin) < TOL, f"ymin: expected {expected_ymin:.4f}, got {bb.ymin:.4f}"
        assert abs(bb.ymax - expected_ymax) < TOL, f"ymax: expected {expected_ymax:.4f}, got {bb.ymax:.4f}"
        assert abs(bb.zmin - expected_zmin) < TOL, f"zmin: expected {expected_zmin:.4f}, got {bb.zmin:.4f}"
        assert abs(bb.zmax - expected_zmax) < TOL, f"zmax: expected {expected_zmax:.4f}, got {bb.zmax:.4f}"
    
        # Height check
        assert abs(bb.zlen - cyl_height) < TOL, f"Height: expected {cyl_height}, got {bb.zlen:.4f}"
    
        # Cylindrical faces: outer cylinder + inner hole = 2
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # Volume: cylinder ring + channel box (minus overlap with cylinder)
        # Just check it's positive and reasonable
        ring_vol = math.pi * (cyl_radius**2 - hole_radius**2) * cyl_height
        chan_vol = chan_length * chan_width * chan_depth
        # The channel overlaps with the cylinder, so actual vol < ring_vol + chan_vol
        assert vol > ring_vol, f"Volume should be > ring volume {ring_vol:.4f}, got {vol:.4f}"
        assert vol < ring_vol + chan_vol + TOL, f"Volume should be < ring+chan {ring_vol+chan_vol:.4f}, got {vol:.4f}"
    
        # Check hole exists: a point at center should be outside the solid
        center_point = (0, 0, 0)
        is_inside = result.val().isInside(center_point)
        assert not is_inside, f"Center point should be inside hole (outside solid), but isInside={is_inside}"
    
        # Check channel exists: a point at chan_outer_x - small offset should be inside
        chan_test_point = (chan_outer_x - 0.01, 0, 0)
        is_chan_inside = result.val().isInside(chan_test_point)
        assert is_chan_inside, f"Channel test point {chan_test_point} should be inside solid, but isInside={is_chan_inside}"
    
        print("\n[Final] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00672309/gpt_generated.stl')
