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
        # --- Parameters (mm) ---
        long_leg_len = 200.0     # overall X length of the L footprint
        short_leg_len = 60.0     # overall Y length of the L footprint
        leg_width = 30.0         # thickness of each leg in the 2D L profile
        extrude_thk = 10.0       # Z thickness
    
        # --- Step 1: Define an L-shaped 2D outline (single closed wire) ---
        # Footprint bounding box centered at (0,0):
        x0 = -long_leg_len / 2.0
        x1 = x0 + leg_width
        x2 = long_leg_len / 2.0
    
        y0 = -short_leg_len / 2.0
        y1 = y0 + leg_width
        y2 = short_leg_len / 2.0
    
        # L outline (counter-clockwise), starting at bottom-left corner:
        # (x0,y0) -> (x2,y0) -> (x2,y1) -> (x1,y1) -> (x1,y2) -> (x0,y2) -> close
        result = (
            cq.Workplane("XY")
            .moveTo(x0, y0)
            .lineTo(x2, y0)
            .lineTo(x2, y1)
            .lineTo(x1, y1)
            .lineTo(x1, y2)
            .lineTo(x0, y2)
            .close()
            .extrude(extrude_thk)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - long_leg_len) < TOL, f"Overall X length: expected {long_leg_len}, got {bb.xlen}"
        assert abs(bb.ylen - short_leg_len) < TOL, f"Overall Y length: expected {short_leg_len}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_thk) < TOL, f"Overall Z thickness: expected {extrude_thk}, got {bb.zlen}"
    
        # Extrude direction/placement from XY plane
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_thk) < TOL, f"Z max: expected {extrude_thk}, got {bb.zmax}"
    
        # Bounding box should be centered at (0,0) by construction; Z center at extrude_thk/2
        bb_center = solid.CenterOfBoundBox()
        assert abs(bb_center.x - 0.0) < TOL, f"BB center X: expected 0.0, got {bb_center.x}"
        assert abs(bb_center.y - 0.0) < TOL, f"BB center Y: expected 0.0, got {bb_center.y}"
        assert abs(bb_center.z - extrude_thk / 2.0) < TOL, f"BB center Z: expected {extrude_thk/2.0}, got {bb_center.z}"
    
        # Volume = (area of L) * thickness; L area = outer rect minus missing top-right rect
        outer_area = long_leg_len * short_leg_len
        missing_area = (long_leg_len - leg_width) * (short_leg_len - leg_width)
        area_2d = outer_area - missing_area
        expected_vol = area_2d * extrude_thk
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Exactly one solid, purely prismatic (no cylinders)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Face count should be deterministic for this simple L-extrusion:
        # 2 faces (top+bottom) + 6 vertical side faces (from 6 outline edges) = 8
        face_cnt = result.faces().size()
        assert face_cnt == 8, f"Total faces: expected 8, got {face_cnt}"
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 8, f"Planar faces: expected 8, got {plane_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00672291/gpt_generated.stl')
