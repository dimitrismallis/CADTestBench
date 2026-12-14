import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bbox_info(obj):
        bb = obj.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen), (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
    
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Parameters ---
        height = 0.010714
        outer_d = 1.5
        inner_d = outer_d - 0.342858  # 0.171429*2
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        wall_thickness = outer_r - inner_r  # radial thickness
        hole_d = 0.105429
        hole_r = hole_d / 2.0
    
        # radius for hole centers: (outer_d/2 - (outer_d - inner_d)/4)
        hole_center_radius = outer_d / 2.0 - (outer_d - inner_d) / 4.0
    
        # Three holes, triangular formation (equilateral, 120 degrees apart)
        hole_pts = [
            (hole_center_radius * math.cos(math.radians(a)),
             hole_center_radius * math.sin(math.radians(a)))
            for a in (0, 120, 240)
        ]
    
        print("[Step 1 - Parameters]")
        print(f"  height={height}")
        print(f"  outer_d={outer_d}, inner_d={inner_d}")
        print(f"  outer_r={outer_r}, inner_r={inner_r}, wall_thickness(radial)={wall_thickness}")
        print(f"  hole_d={hole_d}, hole_center_radius={hole_center_radius}")
        print(f"  hole_pts={hole_pts}")
        print(
            "  PASS" if (inner_d > 0 and outer_d > inner_d and height > 0 and hole_center_radius > 0)
            else "  MISMATCH: invalid derived parameters"
        )
    
        # --- Step 2: Base ring (annulus) extruded to height ---
        ring = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(height)
        )
    
        # --- Debug: Step 2 ---
        ring_solid = ring.val()
        bb, lens, ext = _bbox_info(ring_solid)
        expected_x = outer_d
        expected_y = outer_d
        expected_z = height
        expected_ring_vol = math.pi * (outer_r**2 - inner_r**2) * height
    
        print("[Step 2 - Base ring]")
        print(f"  BoundingBox lens: x={lens[0]:.6f}, y={lens[1]:.6f}, z={lens[2]:.6f}")
        print(f"  Expected lens:    x={expected_x:.6f}, y={expected_y:.6f}, z={expected_z:.6f}")
        print(f"  Volume: {ring_solid.Volume():.9f}, expected ~{expected_ring_vol:.9f}")
        print(f"  Faces: {ring.faces().size()} (expect 4: top, bottom, inner cyl, outer cyl)")
        print(
            "  PASS" if (abs(lens[0] - expected_x) < 1e-5 and abs(lens[1] - expected_y) < 1e-5 and abs(lens[2] - expected_z) < 1e-6)
            else "  MISMATCH: ring bounding box dimensions off"
        )
    
        # --- Step 3: Cut three through-holes in triangular pattern ---
        ring_with_holes = (
            ring
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        # --- Debug: Step 3 ---
        s3 = ring_with_holes.val()
        bb3, lens3, ext3 = _bbox_info(s3)
        hole_vol = 3 * math.pi * (hole_r**2) * height
        expected_vol3 = expected_ring_vol - hole_vol
    
        print("[Step 3 - 3 holes cut]")
        print(f"  BoundingBox lens: x={lens3[0]:.6f}, y={lens3[1]:.6f}, z={lens3[2]:.6f} (should match ring)")
        print(f"  Volume: {s3.Volume():.9f}, expected ~{expected_vol3:.9f}")
        cyl_faces = ring_with_holes.faces("%CYLINDER").size()
        # Expect: outer cylinder + inner cylinder + 3 hole cylinders = 5
        print(f"  Cylindrical faces: {cyl_faces} (expected 5: OD, ID, 3 holes)")
        print(
            "  PASS" if (abs(lens3[0] - expected_x) < 1e-5 and abs(lens3[1] - expected_y) < 1e-5 and abs(lens3[2] - expected_z) < 1e-6 and cyl_faces == 5)
            else "  MISMATCH: bbox or cylindrical face count unexpected"
        )
    
        # --- Step 4: Rotate final object by -90 degrees around Z axis ---
        result = ring_with_holes.rotate((0, 0, 0), (0, 0, 1), -90)
    
        # --- Debug: Step 4 ---
        s4 = result.val()
        bb4, lens4, ext4 = _bbox_info(s4)
        print("[Step 4 - Rotated -90deg about Z]")
        print(f"  BoundingBox lens: x={lens4[0]:.6f}, y={lens4[1]:.6f}, z={lens4[2]:.6f} (rotation about Z keeps lens for circular ring)")
        print(f"  Volume: {s4.Volume():.9f} (should match Step 3)")
        print(
            "  PASS" if (abs(s4.Volume() - s3.Volume()) / max(s3.Volume(), 1e-12) < 1e-9)
            else "  MISMATCH: volume changed after rotation"
        )
    
        # --- Final object verification ---
        TOL_L = 1e-5
        TOL_H = 1e-6
        TOL_VOL_REL = 0.01  # 1% relative tolerance
    
        solid = result.val()
        bbF = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bbF.xlen - outer_d) < TOL_L, f"Overall X len: expected {outer_d}, got {bbF.xlen}"
        assert abs(bbF.ylen - outer_d) < TOL_L, f"Overall Y len: expected {outer_d}, got {bbF.ylen}"
        assert abs(bbF.zlen - height) < TOL_H, f"Overall Z len (height): expected {height}, got {bbF.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Face type checks
        cylF = result.faces("%CYLINDER").size()
        assert cylF == 5, f"Cylindrical faces: expected 5 (OD, ID, 3 holes), got {cylF}"
    
        # Volume check against analytic expectation
        expected_total_vol = math.pi * (outer_r**2 - inner_r**2) * height - 3 * math.pi * (hole_r**2) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < TOL_VOL_REL, f"Volume: expected ~{expected_total_vol}, got {actual_vol}, rel_err={rel_err:.4f}"
    
        # Center of mass should be near origin for symmetric ring with 3 equidistant holes
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"Center of mass XY expected near (0,0), got ({com.x},{com.y})"
        assert abs(com.z - height / 2.0) < 1e-6, f"Center of mass Z expected {height/2.0}, got {com.z}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00521000/gpt_generated.stl')
