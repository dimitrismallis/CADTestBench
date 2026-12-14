import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_radius = 30.0
        inner_radius = 22.0   # marginally smaller radius for cutout
        height = 10.0
        angle_deg = 60.0      # minor sector angle (< 180°)
        angle_rad = math.radians(angle_deg)
    
        # Sector spans from -angle/2 to +angle/2 (symmetric about X axis)
        half_angle = angle_deg / 2.0
        half_rad = math.radians(half_angle)
    
        # Key points for outer sector (centered at origin, symmetric about X axis)
        p_arc_start = (outer_radius * math.cos(-half_rad), outer_radius * math.sin(-half_rad))
        p_arc_end   = (outer_radius * math.cos(half_rad),  outer_radius * math.sin(half_rad))
        p_arc_mid   = (outer_radius, 0.0)
    
        print(f"[Params] outer_radius={outer_radius}, inner_radius={inner_radius}, height={height}, angle={angle_deg}°")
        print(f"[Params] Outer arc start: {p_arc_start}")
        print(f"[Params] Outer arc mid:   {p_arc_mid}")
        print(f"[Params] Outer arc end:   {p_arc_end}")
    
        # --- Step 1: Create outer sector sketch and extrude ---
        outer_sector = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(p_arc_start[0], p_arc_start[1])
            .threePointArc(p_arc_mid, p_arc_end)
            .lineTo(0, 0)
            .close()
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = outer_sector.val().BoundingBox()
        vol1 = outer_sector.val().Volume()
        expected_vol1 = (angle_deg / 360.0) * math.pi * outer_radius**2 * height
        face_count1 = outer_sector.faces().size()
        cyl_count1 = outer_sector.faces("%Cylinder").size()
        print(f"\n[Step 1 - Outer Sector Extrude]")
        print(f"  BBox: x=[{bb1.xmin:.2f}, {bb1.xmax:.2f}] xlen={bb1.xlen:.2f}")
        print(f"  BBox: y=[{bb1.ymin:.2f}, {bb1.ymax:.2f}] ylen={bb1.ylen:.2f}")
        print(f"  BBox: z=[{bb1.zmin:.2f}, {bb1.zmax:.2f}] zlen={bb1.zlen:.2f}")
        print(f"  Volume: {vol1:.4f} (expected ~{expected_vol1:.4f})")
        print(f"  Faces: {face_count1} (expected 5: top, bottom, 2 flat sides, 1 curved)")
        print(f"  Cylindrical faces: {cyl_count1} (expected 1)")
        print(f"  Volume {'PASS' if abs(vol1 - expected_vol1)/expected_vol1 < 0.01 else 'MISMATCH'}")
        print(f"  Faces {'PASS' if face_count1 == 5 else 'MISMATCH'}")
        print(f"  Cyl faces {'PASS' if cyl_count1 == 1 else 'MISMATCH'}")
    
        # --- Step 2: Create inner sector sketch on top face and cut downward ---
        # Inner sector uses same angle but smaller radius — cuts from origin to inner_radius
        p_inner_start = (inner_radius * math.cos(-half_rad), inner_radius * math.sin(-half_rad))
        p_inner_end   = (inner_radius * math.cos(half_rad),  inner_radius * math.sin(half_rad))
        p_inner_mid   = (inner_radius, 0.0)
    
        print(f"\n[Params] Inner arc start: {p_inner_start}")
        print(f"[Params] Inner arc mid:   {p_inner_mid}")
        print(f"[Params] Inner arc end:   {p_inner_end}")
    
        result = (
            outer_sector
            .faces(">Z")
            .workplane()
            .moveTo(0, 0)
            .lineTo(p_inner_start[0], p_inner_start[1])
            .threePointArc(p_inner_mid, p_inner_end)
            .lineTo(0, 0)
            .close()
            .cutBlind(-height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        # The result is an arc-shaped wall: outer sector minus inner sector
        # Volume = (angle/360) * pi * (R_outer^2 - R_inner^2) * height
        expected_vol2 = (angle_deg / 360.0) * math.pi * (outer_radius**2 - inner_radius**2) * height
        face_count2 = result.faces().size()
        cyl_count2 = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Inner Cutout]")
        print(f"  BBox: x=[{bb2.xmin:.2f}, {bb2.xmax:.2f}] xlen={bb2.xlen:.2f}")
        print(f"  BBox: y=[{bb2.ymin:.2f}, {bb2.ymax:.2f}] ylen={bb2.ylen:.2f}")
        print(f"  BBox: z=[{bb2.zmin:.2f}, {bb2.zmax:.2f}] zlen={bb2.zlen:.2f}")
        print(f"  Volume: {vol2:.4f} (expected ~{expected_vol2:.4f})")
        print(f"  Faces: {face_count2} (expected 6: top, bottom, 2 flat radial sides, outer curve, inner curve)")
        print(f"  Cylindrical faces: {cyl_count2} (expected 2: inner and outer)")
        print(f"  Volume {'PASS' if abs(vol2 - expected_vol2)/expected_vol2 < 0.01 else 'MISMATCH'}")
        print(f"  Faces {'PASS' if face_count2 == 6 else 'MISMATCH'}")
        print(f"  Cyl faces {'PASS' if cyl_count2 == 2 else 'MISMATCH'}")
    
        # --- Debug: Point-in-solid checks ---
        mid_z = height / 2.0
        mid_radius = (inner_radius + outer_radius) / 2.0  # midpoint between inner and outer walls
    
        # A point at mid-radius along X axis (angle=0), mid-height — should be INSIDE the solid wall
        point_in_wall = cq.Vector(mid_radius, 0, mid_z)
        # A point inside the hollow cavity (well inside inner_radius) — should be OUTSIDE
        point_in_cavity = cq.Vector(inner_radius * 0.5, 0, mid_z)
        # A point beyond outer radius — should be OUTSIDE
        point_outside = cq.Vector(outer_radius + 2.0, 0, mid_z)
        # A point at 90° (outside the sector angle) — should be OUTSIDE
        point_wrong_angle = cq.Vector(mid_radius * math.cos(math.radians(90)), 
                                       mid_radius * math.sin(math.radians(90)), mid_z)
    
        solid_shape = result.val()
        print(f"\n[Debug - Point checks]")
        print(f"  Point in wall ({mid_radius:.1f}, 0, {mid_z}): isInside={solid_shape.isInside(point_in_wall)} (expected True)")
        print(f"  Point in cavity ({inner_radius*0.5:.1f}, 0, {mid_z}): isInside={solid_shape.isInside(point_in_cavity)} (expected False)")
        print(f"  Point outside ({outer_radius+2:.1f}, 0, {mid_z}): isInside={solid_shape.isInside(point_outside)} (expected False)")
        print(f"  Point wrong angle: isInside={solid_shape.isInside(point_wrong_angle)} (expected False)")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box: X spans from inner_radius*cos(half_angle) to outer_radius
        # xmin is the x-coordinate of the inner arc endpoints
        expected_xmin = inner_radius * math.cos(half_rad)
        expected_xmax = outer_radius
        assert bb.xmin >= expected_xmin - 0.5, \
            f"xmin should be >= {expected_xmin:.2f}, got {bb.xmin:.2f}"
        assert abs(bb.xmax - expected_xmax) < 0.5, \
            f"xmax should be ~{expected_xmax:.2f}, got {bb.xmax:.2f}"
    
        # Y: symmetric about X axis, extent = outer_radius * sin(half_angle)
        expected_y_extent = outer_radius * math.sin(half_rad)
        assert abs(bb.ymax - expected_y_extent) < 0.5, \
            f"ymax should be ~{expected_y_extent:.2f}, got {bb.ymax:.2f}"
        assert abs(bb.ymin + expected_y_extent) < 0.5, \
            f"ymin should be ~{-expected_y_extent:.2f}, got {bb.ymin:.2f}"
    
        # Z: from 0 to height
        assert abs(bb.zmin) < TOL, f"zmin should be 0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"zmax should be {height}, got {bb.zmax}"
        assert abs(bb.zlen - height) < TOL, f"zlen should be {height}, got {bb.zlen}"
    
        # Volume: arc-wall = (angle/360) * pi * (R_outer^2 - R_inner^2) * height
        expected_vol = (angle_deg / 360.0) * math.pi * (outer_radius**2 - inner_radius**2) * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: top, bottom, 2 flat radial sides, 1 outer cylinder, 1 inner cylinder = 6
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # Cylindrical face count: 2 (inner and outer curved surfaces)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Top and bottom planar faces
        assert result.faces(">Z").size() == 1, \
            f"Top face: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, \
            f"Bottom face: expected 1, got {result.faces('<Z').size()}"
    
        # Point-in-solid: mid-wall point should be inside
        assert solid_shape.isInside(point_in_wall), \
            f"Point at mid-radius ({mid_radius:.1f}, 0, {mid_z}) should be inside the solid wall"
    
        # Point-in-solid: cavity point should be outside
        assert not solid_shape.isInside(point_in_cavity), \
            f"Point inside hollow cavity ({inner_radius*0.5:.1f}, 0, {mid_z}) should NOT be inside solid"
    
        # Point-in-solid: point beyond outer radius should be outside
        assert not solid_shape.isInside(point_outside), \
            f"Point beyond outer radius ({outer_radius+2:.1f}, 0, {mid_z}) should NOT be inside solid"
    
        # Point-in-solid: point at wrong angle should be outside
        assert not solid_shape.isInside(point_wrong_angle), \
            f"Point at 90° angle should NOT be inside solid (sector only spans ±{half_angle}°)"
    
        print("\n[Final Verification] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00684841/gpt_generated.stl')
