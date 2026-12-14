import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ---------------- Parameters ----------------
        L = 160.0
        W = 80.0
        corner_cut = 20.0
        plate_t = 6.0
    
        hex_flat_d = 60.0
        leg_h = 90.0
    
        # ---------------- Step 1: Octagonal surface (rectangle with corner cuts) ----------------
        # Build the resulting octagon explicitly (equivalent to cutting right triangles from corners).
        x0, x1 = -L/2.0, L/2.0
        y0, y1 = -W/2.0, W/2.0
        c = corner_cut
    
        pts = [
            (x0 + c, y1),
            (x1 - c, y1),
            (x1, y1 - c),
            (x1, y0 + c),
            (x1 - c, y0),
            (x0 + c, y0),
            (x0, y0 + c),
            (x0, y1 - c),
        ]
    
        plate = cq.Workplane("XY").polyline(pts).close().extrude(plate_t)
    
        # ---------------- Step 2: Two symmetric hex legs aligned to plate ends ----------------
        # across-flats AF = sqrt(3) * R (circumradius)
        hex_R = hex_flat_d / math.sqrt(3.0)
        hex_circ_d = 2.0 * hex_R
    
        x_center = (L / 2.0) - hex_R  # align outer vertex with plate end
    
        result = (
            plate
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(-x_center, 0.0), (x_center, 0.0)])
            .polygon(6, hex_circ_d)
            .extrude(leg_h)  # bottom-face workplane normal is -Z, so positive extrudes downward
        )
    
        # ---------------- Final object verification ----------------
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        expected_xlen = L
        expected_ylen = W
        expected_zlen = plate_t + leg_h
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        assert abs(bb.zmax - plate_t) < TOL, f"Z max: expected {plate_t}, got {bb.zmax}"
        assert abs(bb.zmin + leg_h) < TOL, f"Z min: expected {-leg_h}, got {bb.zmin}"
    
        # Alignment to plate ends
        assert abs(bb.xmax - (L/2.0)) < TOL, f"X max: expected {L/2.0}, got {bb.xmax}"
        assert abs(bb.xmin + (L/2.0)) < TOL, f"X min: expected {-L/2.0}, got {bb.xmin}"
    
        # Faces: top face single
        assert result.faces(">Z").size() == 1, f"Top faces: expected 1, got {result.faces('>Z').size()}"
        # Two leg bottoms at min Z
        assert result.faces("<Z").size() == 2, f"Bottom-most faces: expected 2, got {result.faces('<Z').size()}"
    
        # Vertical planar faces: 8 (octagon perimeter) + 12 (two hex legs) = 20
        vertical_planar_faces = result.faces("%Plane").faces("#Z")
        assert vertical_planar_faces.size() == 20, (
            f"Vertical planar faces: expected 20, got {vertical_planar_faces.size()}"
        )
    
        # Vertical straight edges: 8 (octagon) + 24 (two hexes) = 32
        vertical_line_edges = result.edges("%Line").edges("|Z")
        assert vertical_line_edges.size() == 32, (
            f"Vertical straight edges: expected 32, got {vertical_line_edges.size()}"
        )
    
        # Volume
        plate_area = (L * W) - 4.0 * (0.5 * corner_cut * corner_cut)
        hex_area = (math.sqrt(3.0) / 2.0) * (hex_flat_d ** 2)
        expected_vol = plate_area * plate_t + 2.0 * hex_area * leg_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Containment checks
        assert solid.isInside((0, 0, plate_t/2), tolerance=1e-6), "Containment: expected point inside plate"
        assert solid.isInside((x_center, 0, -leg_h/2), tolerance=1e-6), "Containment: expected point inside right leg"
        assert solid.isInside((-x_center, 0, -leg_h/2), tolerance=1e-6), "Containment: expected point inside left leg"
        assert not solid.isInside((L/2 - 1, W/2 - 1, plate_t/2), tolerance=1e-6), (
            "Containment: expected point near removed corner to be outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00998698/gpt_generated.stl')
