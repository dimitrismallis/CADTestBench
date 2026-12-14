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
        rect_len = 0.75
        rect_wid = 0.75
        semi_d = 0.75
        semi_r = semi_d / 2.0
        height = 0.16071
    
        hole_d = 0.267857
        hole_r = hole_d / 2.0
    
        # --- Step 1: Outer 2D profile (filled) ---
        # Rectangle centered at (0,0); add circle centered at (0, -rect_wid/2)
        outer_face = (
            cq.Workplane("XY")
            .rect(rect_len, rect_wid)
            .center(0, -rect_wid / 2.0)
            .circle(semi_r)
            .combine()
        )
    
        # --- Step 2: Extrude to thickness ---
        tag = outer_face.extrude(height)
    
        # --- Step 3: Hole cut at (0, -rect_wid/2) through entire thickness ---
        # Do the cut from the global top plane to avoid any workplane-origin ambiguity.
        hole_cutter = (
            cq.Workplane("XY", origin=(0, 0, height))
            .center(0, -rect_wid / 2.0)
            .circle(hole_r)
            .extrude(-height, combine=False)
        )
        result = tag.cut(hole_cutter)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = rect_len
        expected_y = 1.125
        expected_z = height
    
        assert abs(bb.xlen - expected_x) < TOL, f"BB X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"BB Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"BB Z: expected {expected_z}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"BB zmax: expected {height}, got {bb.zmax}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (hole), got {cyl_faces}"
    
        # Prismatic volume check: volume equals top face area * height
        top_face = result.faces(">Z").val()
        expected_vol = top_face.Area() * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.005, (
            f"Volume(prismatic): expected ~{expected_vol:.8f}, got {actual_vol:.8f} (rel err {rel_err:.4%})"
        )
    
        # Hole radius check: find a top-face circular edge with radius ~ hole_r
        circ_edges = result.faces(">Z").edges("%Circle").vals()
        assert len(circ_edges) >= 2, (
            f"Top face circle edges: expected at least 2 (outer + hole), got {len(circ_edges)}"
        )
        radii = [e.radius() for e in circ_edges]
        hole_r_actual = min(radii, key=lambda r: abs(r - hole_r))
        assert abs(hole_r_actual - hole_r) < 5e-4, (
            f"Hole radius: expected {hole_r}, got {hole_r_actual} (all radii={radii})"
        )
    
        # Containment sanity
        hole_center = cq.Vector(0, -rect_wid / 2.0, height / 2.0)
        assert not solid.isInside(hole_center, tolerance=1e-7), (
            "Hole center containment: expected hole center to be outside (void), but isInside returned True"
        )
        material_point = cq.Vector(0, rect_wid / 4.0, height / 2.0)
        assert solid.isInside(material_point, tolerance=1e-7), (
            "Material containment: expected point in rectangle to be inside solid, but isInside returned False"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00031303/gpt_generated.stl')
