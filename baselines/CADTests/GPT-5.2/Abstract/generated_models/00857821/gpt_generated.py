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
        r = 15.0
        lobe_dx = 15.0
        lobe_cy = 8.0
        tip_y = -28.0
        extrude_h = 10.0
    
        # --- Step 1: Build a single closed heart wire on XY plane (no 2D union needed) ---
        # Construct a classic heart outline:
        # Start at bottom tip -> left shoulder -> left arc over to top center -> right arc -> right shoulder -> back to tip.
        tip = (0.0, tip_y)
    
        left_shoulder = (-2.0 * r, lobe_cy)     # where triangle meets left side
        right_shoulder = (2.0 * r, lobe_cy)
    
        # Circle lobe key points:
        left_top = (-lobe_dx, lobe_cy + r)
        right_top = (lobe_dx, lobe_cy + r)
        top_mid = (0.0, lobe_cy + 0.6 * r)      # slight dip at top center
    
        # Use two 3-point arcs: left_shoulder -> left_top -> top_mid, and top_mid -> right_top -> right_shoulder
        heart_wire_wp = (
            cq.Workplane("XY")
            .moveTo(*tip)
            .lineTo(*left_shoulder)
            .threePointArc(left_top, top_mid)
            .threePointArc(right_top, right_shoulder)
            .lineTo(*tip)
            .close()
        )
    
        # --- Step 2: Extrude the heart profile ---
        result = heart_wire_wp.extrude(extrude_h)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Z extents
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_h) < TOL, f"Z max: expected {extrude_h}, got {bb.zmax}"
        assert abs(bb.zlen - extrude_h) < TOL, f"Z len: expected {extrude_h}, got {bb.zlen}"
    
        # Symmetry about YZ plane
        x_center = 0.5 * (bb.xmin + bb.xmax)
        assert abs(x_center - 0.0) < TOL, f"X center: expected 0.0, got {x_center}"
    
        # Expected overall extents: maximum x should be around right_shoulder.x (= 30) (arcs stay within)
        expected_xlen = 2.0 * abs(right_shoulder[0])  # 60
        assert abs(bb.xlen - expected_xlen) < 0.5, f"X len: expected ~{expected_xlen}, got {bb.xlen}"
    
        expected_ymin = tip_y
        expected_ymax = lobe_cy + r
        assert abs(bb.ymin - expected_ymin) < 0.5, f"Y min: expected ~{expected_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - expected_ymax) < 0.5, f"Y max: expected ~{expected_ymax}, got {bb.ymax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Faces: at least 2 planar (top/bottom)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 2, f"Planar faces: expected 2, got {planar_faces}"
    
        # Some curved faces should exist (from arcs extruded => cylindrical or more general ruled surfaces)
        # Often arc extrusion yields cylindrical faces.
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1 from arcs, got {cyl_faces}"
    
        # Volume check: bottom area * height
        bottom_face = result.faces("<Z").val()
        profile_area = bottom_face.Area()
        expected_vol = profile_area * extrude_h
        actual_vol = solid.Volume()
        assert expected_vol > 0, f"Expected volume: expected >0, got {expected_vol}"
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Center of mass X symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-3, f"Center of mass X: expected ~0, got {com.x}"
    
        # Containment sanity
        assert solid.isInside((0, (tip_y + (lobe_cy + r)) * 0.5, extrude_h * 0.5), tolerance=1e-6), (
            "Containment: expected mid-heart point inside"
        )
        assert not solid.isInside((bb.xmax + 5, 0, extrude_h * 0.5), tolerance=1e-6), (
            "Containment: expected point outside bounding box to be outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00857821/gpt_generated.stl')
