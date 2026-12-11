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
        # --- Parameters (units as-given) ---
        L = 0.75
        W = 0.199115
        H = 0.165929
    
        # U-shape parameters (not fully specified by prompt; choose reasonable wall thickness)
        wall = 0.05
        assert 0 < wall < W / 2, "wall must be smaller than half the U width"
        assert 0 < wall < L / 2, "wall must be smaller than half the U length"
    
        inner_L = L - 2 * wall
        inner_W = W - wall  # leaves bottom wall thickness=wall, opening at +Y side
    
        # Tabs ("square sketches" but dimensions are rectangular in prompt)
        tab_x = 0.126106
        tab_y = 0.225664
        overlap = 0.01  # slight overlap into the U at corners
    
        # --- Step 1: Base U-shaped prism ---
        u_body = (
            cq.Workplane("XY")
            .rect(L, W)
            .extrude(H)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, wall / 2)
            .rect(inner_L, inner_W)
            .cutThruAll()
        )
    
        # --- Step 2: Two bottom-corner tabs, positioned to overlap slightly with U corners ---
        # Placement: tabs extend past U in X by overlap each side; overlap into U in Y by overlap at y=-W/2
        left_center_x = -L / 2 + tab_x / 2 - overlap
        right_center_x = L / 2 - tab_x / 2 + overlap
        center_y = -W / 2 - tab_y / 2 + overlap
    
        tabs = (
            cq.Workplane("XY")
            .pushPoints([(left_center_x, center_y), (right_center_x, center_y)])
            .rect(tab_x, tab_y)
            .extrude(H)
        )
    
        # --- Step 3: Union ---
        result = u_body.union(tabs)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box expectations
        expected_xlen = L + 2 * overlap
        expected_ylen = (W / 2) - (-W / 2 - tab_y + overlap)  # ymax - ymin
        expected_zlen = H
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z height: expected {expected_zlen}, got {bb.zlen}"
    
        expected_xmin = -L / 2 - overlap
        expected_xmax = L / 2 + overlap
        assert abs(bb.xmin - expected_xmin) < TOL and abs(bb.xmax - expected_xmax) < TOL, (
            f"X extents: expected [{expected_xmin}, {expected_xmax}], got [{bb.xmin}, {bb.xmax}]"
        )
    
        expected_ymax = W / 2
        expected_ymin = -W / 2 - tab_y + overlap
        assert abs(bb.ymax - expected_ymax) < TOL and abs(bb.ymin - expected_ymin) < TOL, (
            f"Y extents: expected [{expected_ymin}, {expected_ymax}], got [{bb.ymin}, {bb.ymax}]"
        )
    
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - H) < TOL, (
            f"Z extents: expected [0, {H}], got [{bb.zmin}, {bb.zmax}]"
        )
    
        # Volume check:
        # U volume = (outer area - inner cutout area) * H
        outer_area = L * W
        inner_area = inner_L * inner_W
        u_vol = (outer_area - inner_area) * H
    
        tabs_vol = 2 * (tab_x * tab_y) * H
    
        # Overlap between each tab and U:
        # In X, tab portion inside the U footprint is (tab_x - overlap) since it protrudes by overlap beyond the side.
        # In Y, tab intrudes into the U by overlap (tab top at -W/2 + overlap).
        overlap_area_per_tab = (tab_x - overlap) * overlap
        overlap_vol = 2 * overlap_area_per_tab * H
    
        expected_vol = u_vol + tabs_vol - overlap_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Type/face sanity: prismatic => all planar faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        planar_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert planar_faces == total_faces, f"Planar faces == total faces: expected {total_faces}, got {planar_faces}"
        assert total_faces >= 10, f"Total faces: expected >=10 for U + tabs, got {total_faces}"
    
        # Symmetry about YZ plane => COM.x ~ 0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
    
        # Containment checks
        assert solid.isInside((left_center_x, center_y, H / 2), tolerance=1e-8), (
            "Containment: expected point inside left tab, but it was outside."
        )
        # Point in the U opening (cutout), near its top-center: should be outside
        y_in_cutout = wall / 2 + inner_W / 2 - 1e-4
        assert not solid.isInside((0.0, y_in_cutout, H / 2), tolerance=1e-8), (
            f"Containment: expected point inside U void to be outside solid, but it was inside. "
            f"Test point y={y_in_cutout}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00300037/gpt_generated.stl')
