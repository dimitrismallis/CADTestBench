import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_diameter = 1.5
        outer_radius = outer_diameter / 2.0          # 0.75
        subtract_val = 0.203459
        inner_diameter = outer_diameter - 2 * subtract_val  # 1.5 - 0.406918 = 1.093082
        inner_radius = inner_diameter / 2.0          # 0.546541
        height = 0.00656                             # extrusion along X axis
    
        print(f"[Params] outer_diameter={outer_diameter}, inner_diameter={inner_diameter:.6f}")
        print(f"[Params] outer_radius={outer_radius}, inner_radius={inner_radius:.6f}")
        print(f"[Params] height={height}")
    
        # --- Step 1: Create outer cylinder on YZ plane, extrude along +X ---
        # Extrude by full height in one direction, then center it
        result = (
            cq.Workplane("YZ")
            .circle(outer_radius)
            .extrude(height)  # extrudes in +X direction: x=0 to x=height
        )
    
        # --- Debug: Step 1 (outer cylinder) ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Outer Cylinder] xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}")
        print(f"[Step 1 - Outer Cylinder] Expected xlen={height:.6f}, ylen={outer_diameter:.6f}, zlen={outer_diameter:.6f}")
        vol = result.val().Volume()
        expected_outer_vol = math.pi * outer_radius**2 * height
        print(f"[Step 1 - Outer Cylinder] Volume: {vol:.8f}, Expected: {expected_outer_vol:.8f}")
        print(f"[Step 1 - Outer Cylinder] {'PASS' if abs(bb.xlen - height) < 0.0001 else 'MISMATCH: x dimension wrong'}")
    
        # --- Step 2: Cut the inner hole to create the ring ---
        result = (
            result
            .faces(">X")
            .workplane()
            .circle(inner_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 (ring with hole) ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Ring] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        vol = result.val().Volume()
        expected_ring_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        print(f"[Step 2 - Ring] Volume: {vol:.8f}, Expected: {expected_ring_vol:.8f}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Ring] Cylindrical faces: {cyl_faces} (expected: 2)")
        print(f"[Step 2 - Ring] {'PASS' if abs(vol - expected_ring_vol) / expected_ring_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Translate to center the ring so midpoint of height is at x=0 ---
        # Currently x goes from 0 to height, so translate by -height/2
        result = result.translate((-height / 2.0, 0, 0))
    
        # --- Debug: Step 3 (centered ring) ---
        bb = result.val().BoundingBox()
        x_mid = (bb.xmin + bb.xmax) / 2.0
        print(f"[Step 3 - Centered] BoundingBox: xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, xlen={bb.xlen:.6f}")
        print(f"[Step 3 - Centered] X midpoint: {x_mid:.6f} (expected ~0.0)")
        print(f"[Step 3 - Centered] ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        center = result.val().Center()
        print(f"[Step 3 - Centered] Center of mass: x={center.x:.6f}, y={center.y:.6f}, z={center.z:.6f}")
        print(f"[Step 3 - Centered] {'PASS' if abs(x_mid) < 0.0001 else 'MISMATCH: not centered on X'}")
    
        # --- Final object verification ---
        TOL = 0.0001
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - height) < TOL, \
            f"X length (height): expected {height}, got {bb.xlen}"
        assert abs(bb.ylen - outer_diameter) < TOL, \
            f"Y length (outer_diameter): expected {outer_diameter}, got {bb.ylen}"
        assert abs(bb.zlen - outer_diameter) < TOL, \
            f"Z length (outer_diameter): expected {outer_diameter}, got {bb.zlen}"
    
        # Center alignment: midpoint of height should be at x=0
        x_mid = (bb.xmin + bb.xmax) / 2.0
        assert abs(x_mid) < TOL, \
            f"X center (midpoint of height): expected 0.0, got {x_mid}"
    
        # Volume check
        expected_ring_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_ring_vol) / expected_ring_vol < 0.02, \
            f"Volume: expected ~{expected_ring_vol:.8f}, got {actual_vol:.8f}"
    
        # Cylindrical faces: inner and outer curved surfaces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # Planar faces: two flat annular end faces
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 2, f"Planar faces: expected 2, got {planar_faces}"
    
        # Check that a point at the center of the ring is NOT inside the solid (it's a hole)
        center_point = (0.0, 0.0, 0.0)
        is_inside = result.val().isInside(center_point)
        assert not is_inside, \
            f"Center point should be in the hole (not solid), but isInside={is_inside}"
    
        # Check that a point in the ring material IS inside the solid
        mid_radius = (outer_radius + inner_radius) / 2.0
        ring_point = (0.0, mid_radius, 0.0)
        is_ring_inside = result.val().isInside(ring_point)
        assert is_ring_inside, \
            f"Point in ring material should be inside solid, but isInside={is_ring_inside}"
    
        # Check symmetry: xmin and xmax should be equal in magnitude
        assert abs(abs(bb.xmin) - abs(bb.xmax)) < TOL, \
            f"Ring not symmetric about x=0: xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00680715/gpt_generated.stl')
