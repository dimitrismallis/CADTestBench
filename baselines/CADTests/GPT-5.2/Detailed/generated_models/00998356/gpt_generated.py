import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _dist(p, q):
        return math.sqrt((p.x - q[0]) ** 2 + (p.y - q[1]) ** 2 + (p.z - q[2]) ** 2)
    
    
    def _select_nearest_edge(wp: cq.Workplane, selector: str, target_xyz):
        """Return a Workplane whose stack contains the single nearest edge matching selector."""
        edges_wp = wp.edges(selector)
        edges = edges_wp.vals()
        assert len(edges) > 0, f"No edges found for selector {selector}"
        best = min(edges, key=lambda e: _dist(e.CenterOfBoundBox(), target_xyz))
        return wp.newObject([best])
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as provided) ---
        base = 1.19143
        height = 0.85714
        thickness = 0.085714
    
        fillet_r = 0.214604 / 2.0  # effective corner fillet radius
    
        hole_d = 0.094286
        hole_r = hole_d / 2.0
        inset = fillet_r + hole_r + 0.03
    
        top_flat_drop = 0.07
        y_cut = height - top_flat_drop
    
        notch_w = 0.22
        notch_h = 0.06
    
        base_hole_d = 0.12
        base_hole_r = base_hole_d / 2.0
        base_hole_y = 0.12
    
        rot_deg = 90
        translate_vec = (5.0, -3.0, 2.0)
    
        # --- Step 1: Extrude isosceles triangular plate ---
        left = (-base / 2.0, 0.0)
        right = (base / 2.0, 0.0)
        apex = (0.0, height)
    
        solid = (
            cq.Workplane("XY")
            .moveTo(*left)
            .lineTo(*right)
            .lineTo(*apex)
            .close()
            .extrude(thickness)
        )
    
        # --- Step 2: Fillet the two bottom corner vertical edges (manual nearest-edge selection) ---
        zmid = thickness / 2.0
        solid = _select_nearest_edge(solid, "|Z", (left[0], left[1], zmid)).fillet(fillet_r)
        solid = _select_nearest_edge(solid, "|Z", (right[0], right[1], zmid)).fillet(fillet_r)
    
        # --- Step 3: Cut off the top corner to create a flat edge at y=y_cut ---
        # Cut region y > y_cut with a large box.
        cut_box = (
            cq.Workplane("XY")
            .center(0, y_cut + 5 * height)
            .box(10 * base, 10 * height, 5 * thickness, centered=(True, True, False))
        )
        solid = solid.cut(cut_box)
    
        # --- Step 4: Three corner holes (through) ---
        hole_pts = [
            (-base / 2.0 + inset, inset),
            (base / 2.0 - inset, inset),
            (0.0, y_cut - inset),
        ]
        solid = solid.faces(">Z").workplane().pushPoints(hole_pts).hole(hole_d)
    
        # --- Step 5a: Notch cut from top flat edge (through) ---
        solid = (
            solid.faces(">Z").workplane()
            .center(0.0, y_cut - notch_h / 2.0)
            .rect(notch_w, notch_h)
            .cutThruAll()
        )
    
        # --- Step 5b: Base center cylindrical hole (through) ---
        solid = solid.faces(">Z").workplane().center(0.0, base_hole_y).hole(base_hole_d)
    
        # --- Step 6: Rotate and translate ---
        result = solid.rotate((0, 0, 0), (0, 0, 1), rot_deg).translate(translate_vec)
    
        # --- Final object verification ---
        TOL = 1e-2
        s = result.val()
        bb = s.BoundingBox()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Thickness
        assert abs(bb.zlen - thickness) < TOL, f"Thickness (Z): expected {thickness}, got {bb.zlen}"
    
        # Extents (after 90° Z rotation: xlen~y_cut, ylen~base) within generous tolerance due to fillets/notch
        expected_xlen = y_cut
        expected_ylen = base
        assert abs(bb.xlen - expected_xlen) < 0.25, f"Overall X length: expected ~{expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < 0.25, f"Overall Y length: expected ~{expected_ylen}, got {bb.ylen}"
    
        # Top/bottom faces
        assert result.faces(">Z").size() == 1, f"Top faces (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces (<Z): expected 1, got {result.faces('<Z').size()}"
    
        # Cylindrical faces: at least 4 from holes
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 4, f"Cylindrical faces: expected >= 4 (holes), got {cyl_faces}"
    
        # Volume sanity (rough)
        removed_h = height - y_cut
        tri_area = base * height / 2.0
        removed_area = base * (removed_h ** 2) / (2.0 * height)
        approx_area = tri_area - removed_area
        holes_vol = (3 * math.pi * (hole_r ** 2) + math.pi * (base_hole_r ** 2)) * thickness
        notch_vol = notch_w * notch_h * thickness
        approx_vol = approx_area * thickness - holes_vol - notch_vol
    
        actual_vol = s.Volume()
        assert actual_vol > 0, f"Volume: expected positive, got {actual_vol}"
        assert abs(actual_vol - approx_vol) / max(abs(approx_vol), 1e-6) < 0.7, (
            f"Volume: expected ~{approx_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # COM Z near translated mid-plane
        com = cq.Shape.centerOfMass(s)
        assert abs(com.z - (translate_vec[2] + thickness / 2.0)) < 0.2, (
            f"COM Z: expected ~{translate_vec[2] + thickness/2.0}, got {com.z}"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00998356/gpt_generated.stl')
