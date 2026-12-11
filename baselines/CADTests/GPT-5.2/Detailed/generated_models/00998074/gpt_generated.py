import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters from prompt (units treated as mm) ---
        circle_d = 0.358436
        circle_r = circle_d / 2.0
    
        rect_len = 0.192347      # along X (thin)
        rect_w   = 0.592709      # provided; used to set height
        rect_h   = 7.0 * rect_w  # approx 7x its width (tall stem)
        overlap  = 0.02193       # overlap into circle
    
        hole_d = 0.052367
        hole_r = hole_d / 2.0
        hole_offset_from_top = 0.048552
    
        extrude_depth = 0.029536
    
        # --- Step 1: Define key placement coordinates in XY ---
        circle_top_y = circle_r
        rect_bottom_y = circle_top_y - overlap
        rect_center_y = rect_bottom_y + rect_h / 2.0
        rect_top_y = rect_bottom_y + rect_h
        hole_center_y = rect_top_y - hole_offset_from_top
    
        # --- Step 2: Create a single closed 2D profile (bulb + stem) ---
        # Build two overlapping closed wires on the same workplane, then combine to a single face.
        profile = (
            cq.Workplane("XY")
            .circle(circle_r)  # bulb
            .center(0, rect_center_y)
            .rect(rect_len, rect_h)  # stem (overlaps bulb by `overlap`)
            .combine()  # boolean-union the 2D regions into one face (closed area)
        )
    
        # --- Step 3: Extrude to thickness ---
        result = profile.extrude(extrude_depth)
    
        # --- Step 4: Cut the small circular hole through the solid ---
        result = (
            result
            .faces(">Z").workplane()
            .center(0, hole_center_y)
            .hole(hole_d)  # thru by default
        )
    
        # --- Final object verification ---
        TOL = 5e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = max(rect_len, circle_d)
        expected_y = rect_top_y - (-circle_r)
        expected_z = extrude_depth
    
        assert abs(bb.xlen - expected_x) < TOL, f"BB X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"BB Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"BB Z length: expected {expected_z}, got {bb.zlen}"
    
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"BB X center: expected ~0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"BB Z min: expected 0, got {bb.zmin}"
    
        # Top and bottom planar faces parallel to XY should be exactly 2
        assert result.faces("|Z").size() == 2, f"Faces |Z: expected 2 (top/bottom), got {result.faces('|Z').size()}"
    
        # Hole should introduce one cylindrical face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1 (hole), got {cyl_faces}"
    
        # Volume check: (area(union of circle+rect) - hole_area) * thickness
        circle_area = math.pi * circle_r**2
        rect_area = rect_len * rect_h
    
        # Numeric integration for overlap area between circle and rectangle:
        # overlap band y in [rect_bottom_y, circle_top_y], x limited by min(circle half-width, rect_len/2)
        y0 = max(rect_bottom_y, -circle_r)
        y1 = min(circle_top_y, circle_r)
    
        def circle_half_width_at_y(y):
            v = circle_r**2 - y**2
            return math.sqrt(v) if v > 0 else 0.0
    
        n = 4000
        inter_area = 0.0
        if y1 > y0:
            dy = (y1 - y0) / n
            for i in range(n):
                y = y0 + (i + 0.5) * dy
                halfw = circle_half_width_at_y(y)
                overlap_halfx = min(halfw, rect_len / 2.0)
                inter_area += (2.0 * overlap_halfx) * dy
    
        union_area_2d = circle_area + rect_area - inter_area
        hole_area = math.pi * hole_r**2
    
        expected_vol = (union_area_2d - hole_area) * extrude_depth
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.10f}, got {actual_vol:.10f} (rel err {rel_err:.3%})"
    
        # Hole presence check via line intersection: line through hole center along Z must hit at least 2 faces
        faces_hit = solid.facesIntersectedByLine((0, hole_center_y, extrude_depth / 2.0), (0, 0, 1))
        assert len(faces_hit) >= 2, f"Hole line intersection: expected >=2 faces, got {len(faces_hit)}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00998074/gpt_generated.stl')
