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
        # Parameters
        outer_radius = 0.18
        inner_radius = 0.175  # marginally smaller for hollow cut
        sector_angle = 30     # minor sector angle in degrees (assumed)
        extrude_length = 0.750037
        rect_x = 0.0075
        rect_y = 0.750037
    
        # --- Step 1: Create the outer sector profile on XZ plane ---
        # A minor sector: pie-slice shape with given radius and angle
        # We'll build it as a closed wire: origin -> arc -> back to origin
    
        # Sector centered at origin on XZ plane
        # Points: origin, arc from angle -sector_angle/2 to +sector_angle/2
        half_angle = math.radians(sector_angle / 2)
    
        # Start and end points of arc on XZ plane (X = radius*cos, Z = radius*sin)
        arc_start_x = outer_radius * math.cos(-half_angle)
        arc_start_z = outer_radius * math.sin(-half_angle)
        arc_end_x = outer_radius * math.cos(half_angle)
        arc_end_z = outer_radius * math.sin(half_angle)
        arc_mid_x = outer_radius  # midpoint of arc at angle 0
        arc_mid_z = 0.0
    
        # Build sector on XZ plane using Sketch
        # Profile: closed shape - line from origin to arc_start, arc, line back to origin
        outer_sector = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(arc_start_x, arc_start_z)
            .threePointArc((arc_mid_x, arc_mid_z), (arc_end_x, arc_end_z))
            .close()
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Outer sector profile]")
        print(f"  Sector angle: {sector_angle} degrees, outer radius: {outer_radius}")
        print(f"  Arc start: ({arc_start_x:.4f}, {arc_start_z:.4f})")
        print(f"  Arc end: ({arc_end_x:.4f}, {arc_end_z:.4f})")
        print(f"  Arc mid: ({arc_mid_x:.4f}, {arc_mid_z:.4f})")
        wires = outer_sector.size()
        print(f"  Wire count on stack: {wires}")
    
        # --- Step 2: Extrude the outer sector along Y axis ---
        # The path is defined by a rectangle 0.0075 x 0.750037 centered at (-0.00375, 0)
        # Dominant extrusion direction is Y with length 0.750037
        # We extrude from -extrude_length/2 to +extrude_length/2 in Y
    
        outer_solid = outer_sector.extrude(extrude_length)
    
        # --- Debug: Step 2 ---
        bb = outer_solid.val().BoundingBox()
        print(f"\n[Step 2 - Outer solid extrusion]")
        print(f"  BoundingBox: x=[{bb.xmin:.4f}, {bb.xmax:.4f}] xlen={bb.xlen:.4f}")
        print(f"  BoundingBox: y=[{bb.ymin:.4f}, {bb.ymax:.4f}] ylen={bb.ylen:.4f}")
        print(f"  BoundingBox: z=[{bb.zmin:.4f}, {bb.zmax:.4f}] zlen={bb.zlen:.4f}")
        vol = outer_solid.val().Volume()
        # Expected volume: sector area * extrude_length
        sector_area = 0.5 * outer_radius**2 * math.radians(sector_angle)
        expected_vol = sector_area * extrude_length
        print(f"  Volume: {vol:.6f}, Expected ~{expected_vol:.6f}")
        print(f"  Faces: {outer_solid.faces().size()}")
        print(f"  {'PASS' if abs(vol - expected_vol)/expected_vol < 0.05 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Create inner sector profile for cutting ---
        # Same sector angle, marginally smaller radius
        arc_start_x_i = inner_radius * math.cos(-half_angle)
        arc_start_z_i = inner_radius * math.sin(-half_angle)
        arc_end_x_i = inner_radius * math.cos(half_angle)
        arc_end_z_i = inner_radius * math.sin(half_angle)
        arc_mid_x_i = inner_radius
        arc_mid_z_i = 0.0
    
        # Create inner sector as a separate workplane for cutting
        inner_sector = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(arc_start_x_i, arc_start_z_i)
            .threePointArc((arc_mid_x_i, arc_mid_z_i), (arc_end_x_i, arc_end_z_i))
            .close()
        )
    
        # --- Debug: Step 3 ---
        print(f"\n[Step 3 - Inner sector profile]")
        print(f"  Inner radius: {inner_radius}, angle: {sector_angle} degrees")
        print(f"  Arc start: ({arc_start_x_i:.4f}, {arc_start_z_i:.4f})")
        print(f"  Arc end: ({arc_end_x_i:.4f}, {arc_end_z_i:.4f})")
    
        # --- Step 4: Cut the inner sector through the outer solid ---
        # Extrude inner sector and cut from outer solid
        inner_solid_for_cut = inner_sector.extrude(extrude_length)
    
        # Perform boolean cut
        result = outer_solid.cut(inner_solid_for_cut)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 4 - After inner cut]")
        print(f"  BoundingBox: x=[{bb.xmin:.4f}, {bb.xmax:.4f}] xlen={bb.xlen:.4f}")
        print(f"  BoundingBox: y=[{bb.ymin:.4f}, {bb.ymax:.4f}] ylen={bb.ylen:.4f}")
        print(f"  BoundingBox: z=[{bb.zmin:.4f}, {bb.zmax:.4f}] zlen={bb.zlen:.4f}")
        vol_cut = result.val().Volume()
        inner_sector_area = 0.5 * inner_radius**2 * math.radians(sector_angle)
        expected_vol_cut = (sector_area - inner_sector_area) * extrude_length
        print(f"  Volume after cut: {vol_cut:.6f}, Expected ~{expected_vol_cut:.6f}")
        print(f"  Faces: {result.faces().size()}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"  Cylindrical faces: {cyl_faces} (expected 2: inner and outer arc)")
        print(f"  {'PASS' if abs(vol_cut - expected_vol_cut)/expected_vol_cut < 0.05 else 'MISMATCH: cut volume wrong'}")
    
        # --- Step 5: Translate to (0.180047, -0.375015, 0) ---
        result = result.translate((0.180047, -0.375015, 0))
    
        # --- Debug: Step 5 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 5 - After translation]")
        print(f"  BoundingBox: x=[{bb.xmin:.4f}, {bb.xmax:.4f}] xlen={bb.xlen:.4f}")
        print(f"  BoundingBox: y=[{bb.ymin:.4f}, {bb.ymax:.4f}] ylen={bb.ylen:.4f}")
        print(f"  BoundingBox: z=[{bb.zmin:.4f}, {bb.zmax:.4f}] zlen={bb.zlen:.4f}")
        print(f"  Expected x center ~{0.180047:.4f}, y center ~{-0.375015:.4f}")
    
        # --- Step 6: Rotate 180 degrees around Z-axis ---
        result = result.rotate((0, 0, 0), (0, 0, 1), 180)
    
        # --- Debug: Step 6 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 6 - After 180° Z rotation]")
        print(f"  BoundingBox: x=[{bb.xmin:.4f}, {bb.xmax:.4f}] xlen={bb.xlen:.4f}")
        print(f"  BoundingBox: y=[{bb.ymin:.4f}, {bb.ymax:.4f}] ylen={bb.ylen:.4f}")
        print(f"  BoundingBox: z=[{bb.zmin:.4f}, {bb.zmax:.4f}] zlen={bb.zlen:.4f}")
        vol_final = result.val().Volume()
        print(f"  Volume: {vol_final:.6f} (should be same as after cut: {vol_cut:.6f})")
        print(f"  {'PASS' if abs(vol_final - vol_cut)/vol_cut < 0.01 else 'MISMATCH: volume changed after transform'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Volume should be preserved through transforms
        assert abs(result.val().Volume() - vol_cut) / vol_cut < 0.01, \
            f"Volume changed after transform: expected {vol_cut:.6f}, got {result.val().Volume():.6f}"
    
        # Should have cylindrical faces (inner and outer arc surfaces)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 2, \
            f"Expected at least 2 cylindrical faces (inner+outer arc), got {cyl_count}"
    
        # Bounding box Z should span the sector height (approximately outer_radius)
        bb = result.val().BoundingBox()
        assert bb.zlen <= outer_radius + TOL, \
            f"Z extent too large: expected <= {outer_radius + TOL:.4f}, got {bb.zlen:.4f}"
    
        # Y extent should be approximately extrude_length (preserved through rotation)
        # After 180° Z rotation, Y extent stays the same
        assert abs(bb.ylen - extrude_length) < TOL, \
            f"Y extent: expected ~{extrude_length:.4f}, got {bb.ylen:.4f}"
    
        # Volume should be positive (non-degenerate solid)
        assert result.val().Volume() > 0, \
            f"Volume should be positive, got {result.val().Volume():.6f}"
    
        # The cut should have reduced volume compared to outer solid
        outer_vol = outer_solid.val().Volume()
        assert result.val().Volume() < outer_vol, \
            f"Cut volume {result.val().Volume():.6f} should be less than outer solid {outer_vol:.6f}"
    
        print(f"\n[Final verification] All assertions passed!")
        print(f"  Final volume: {result.val().Volume():.6f}")
        print(f"  Final bbox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00684841/gpt_generated.stl')
