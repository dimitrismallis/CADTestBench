import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        side = 40.0          # square side length
        thickness = 10.0     # extrusion height
        cut_r = 12.0         # radius of quarter-circle cutout at top-right corner
        assert cut_r < side, "cut_r must be smaller than side to form a corner cutout"
    
        # --- Step 1: Extrude the square block ---
        block = cq.Workplane("XY").rect(side, side).extrude(thickness)
    
        # --- Step 2: Cut a circular cylinder centered at the top-right corner; intersection removes a quadrant ---
        cx = side / 2.0
        cy = side / 2.0
    
        result = (
            block
            .faces(">Z").workplane(centerOption="ProjectedOrigin")
            .center(cx, cy)
            .circle(cut_r)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - side) < TOL, f"X size: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Y size: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z size: expected {thickness}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"Z max: expected {thickness}, got {bb.zmax}"
    
        # Expected volume: square prism minus quarter-cylinder
        expected_vol = (side * side * thickness) - (math.pi * cut_r * cut_r * thickness / 4.0)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # One cylindrical face from quarter-cylinder wall
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (quarter-cylinder wall), got {cyl_faces}"
    
        # Planar faces: top + bottom + 4 outer sides = 6
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 6, f"Planar faces: expected 6 (top,bottom,4 sides), got {plane_faces}"
    
        # Point-in-solid checks for the removed quadrant near the top-right corner
        corner_center = (cx, cy)
    
        removed_pt = (corner_center[0] - cut_r * 0.4, corner_center[1] - cut_r * 0.4, thickness * 0.5)
        assert solid.isInside(removed_pt, tolerance=1e-6) is False, (
            f"Corner cutout: expected point {removed_pt} to be OUTSIDE solid, but it was inside"
        )
    
        # Pick a point safely outside the cut radius but still inside the square
        remain_pt = (corner_center[0] - cut_r * 1.2, corner_center[1] - cut_r * 0.1, thickness * 0.5)
        # sanity: within square bounds
        assert (-side/2.0) < remain_pt[0] < (side/2.0) and (-side/2.0) < remain_pt[1] < (side/2.0), (
            f"Internal test point construction failed: remain_pt {remain_pt} not inside square footprint"
        )
        dx = remain_pt[0] - corner_center[0]
        dy = remain_pt[1] - corner_center[1]
        assert math.hypot(dx, dy) > cut_r, (
            f"Internal test point construction failed (remain_pt not outside radius): "
            f"distance={math.hypot(dx,dy):.3f}, r={cut_r}"
        )
        assert solid.isInside(remain_pt, tolerance=1e-6) is True, (
            f"Material: expected point {remain_pt} to be INSIDE solid, but it was outside"
        )
    
        # Center of mass should shift away from the removed (+X,+Y) corner toward (-X,-Y)
        com = cq.Shape.centerOfMass(solid)
        assert com.x < 0.0 and com.y < 0.0, (
            f"Center of mass: expected shift toward -X,-Y due to top-right removal; got ({com.x:.3f},{com.y:.3f})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00685823/gpt_generated.stl')
