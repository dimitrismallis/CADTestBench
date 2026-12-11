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
        # --- Parameters (units as given in prompt) ---
        W = 1.30586
        H_rect = 0.616516
        H_total = 1.25576
        notch_base = 0.019678
        notch_height = 0.101205
        thickness = 0.023051
    
        tri_height = H_total - H_rect
        if tri_height <= 0:
            raise ValueError(f"Invalid heights: tri_height must be > 0, got {tri_height}")
    
        # --- Step 1: Define outer pentagon outline (rectangle + isosceles top triangle) ---
        y_rect_top = H_rect / 2.0
        y_rect_bot = -H_rect / 2.0
        y_apex = y_rect_top + tri_height
    
        outer_pts = [
            (-W / 2.0, y_rect_bot),
            ( W / 2.0, y_rect_bot),
            ( W / 2.0, y_rect_top),
            ( 0.0,      y_apex),
            (-W / 2.0, y_rect_top),
        ]
    
        # --- Step 2: Define corner-notch triangles to subtract (bottom-left and bottom-right) ---
        bl = (-W / 2.0, y_rect_bot)
        bl_notch_pts = [
            bl,
            (bl[0] + notch_base, bl[1]),
            (bl[0], bl[1] + notch_height),
        ]
    
        br = (W / 2.0, y_rect_bot)
        br_notch_pts = [
            br,
            (br[0] - notch_base, br[1]),
            (br[0], br[1] + notch_height),
        ]
    
        # Build wires and faces, then subtract notches in 2D
        outer_wire = cq.Workplane("XY").polyline(outer_pts).close().val()
        bl_wire = cq.Workplane("XY").polyline(bl_notch_pts).close().val()
        br_wire = cq.Workplane("XY").polyline(br_notch_pts).close().val()
    
        outer_face = cq.Face.makeFromWires(outer_wire)
        bl_face = cq.Face.makeFromWires(bl_wire)
        br_face = cq.Face.makeFromWires(br_wire)
    
        face = outer_face.cut(bl_face).cut(br_face)
    
        # --- Step 3: Extrude to create 3D plate ---
        result = cq.Workplane("XY").add(face).extrude(thickness)
    
        # --- Step 4: Rotate -90° around Z and translate to requested center location ---
        result = result.rotate((0, 0, 0), (0, 0, 1), -90)
    
        target_center = cq.Vector(0.605354, -0.75, 0.0)
        solid = result.val()
        bb = solid.BoundingBox()
        bb_center = cq.Vector(
            (bb.xmin + bb.xmax) / 2.0,
            (bb.ymin + bb.ymax) / 2.0,
            (bb.zmin + bb.zmax) / 2.0,
        )
        delta = target_center - bb_center
        result = result.translate((delta.x, delta.y, delta.z))
    
        # --- Final object verification ---
        TOL = 1e-3
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        solid = result.val()
        bb = solid.BoundingBox()
    
        # After -90° rotation about Z, the XY extents swap (magnitudes):
        # original X extent = W, original Y extent = H_total -> now X ~ H_total, Y ~ W.
        assert abs(bb.xlen - H_total) < 5 * TOL, f"BB X length: expected ~{H_total}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 5 * TOL, f"BB Y length: expected ~{W}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < 5 * TOL, f"BB Z length: expected ~{thickness}, got {bb.zlen}"
    
        bb_center2 = cq.Vector(
            (bb.xmin + bb.xmax) / 2.0,
            (bb.ymin + bb.ymax) / 2.0,
            (bb.zmin + bb.zmax) / 2.0,
        )
        assert abs(bb_center2.x - target_center.x) < 5 * TOL, f"Center X: expected ~{target_center.x}, got {bb_center2.x}"
        assert abs(bb_center2.y - target_center.y) < 5 * TOL, f"Center Y: expected ~{target_center.y}, got {bb_center2.y}"
        assert abs(bb_center2.z - target_center.z) < 5 * TOL, f"Center Z: expected ~{target_center.z}, got {bb_center2.z}"
    
        # Volume check
        area_outer = W * H_rect + 0.5 * W * tri_height
        area_notch = 0.5 * notch_base * notch_height
        area_expected = area_outer - 2.0 * area_notch
        vol_expected = area_expected * thickness
        vol_actual = solid.Volume()
        rel_err = abs(vol_actual - vol_expected) / vol_expected
        assert rel_err < 0.02, (
            f"Volume: expected ~{vol_expected:.12f}, got {vol_actual:.12f} (rel err {rel_err:.6f})"
        )
    
        # Top/bottom face counts and no cylindrical faces
        assert result.faces(">Z").size() == 1, f"Top faces (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces (<Z): expected 1, got {result.faces('<Z').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Planar faces should be: 2 caps + side faces for each polygon edge.
        # Outer pentagon has 5 edges; two bottom corners are chamfered by notches, adding edges:
        # each notch replaces one corner with 2 edges -> net adds +1 edge per notch => 5 + 2 = 7 side faces.
        # Total planar faces expected = 7 sides + 2 caps = 9.
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 9, f"Planar faces: expected 9 (7 sides + 2 caps), got {planar_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997616/gpt_generated.stl')
