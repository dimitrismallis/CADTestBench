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
        # --- Parameters ---
        width = 60.0          # overall width in X
        height = 40.0         # overall height in Y
        corner_cut = 12.0     # amount removed from each top corner along both axes
        thickness = 3.0       # small extrusion thickness in Z
    
        assert 0 < corner_cut < min(width, height) / 2.0
    
        # --- Step 1: Create an irregular hexagon profile (rectangle with top corners cut off) ---
        # Rectangle corners would be:
        # (-w/2,-h/2), (w/2,-h/2), (w/2,h/2), (-w/2,h/2)
        # After cutting top corners by 'corner_cut', the top edge endpoints shift inward by corner_cut
        w2, h2, c = width / 2.0, height / 2.0, corner_cut
        pts = [
            (-w2, -h2),        # bottom-left
            ( w2, -h2),        # bottom-right
            ( w2,  h2 - c),    # up right side to start of chamfer
            ( w2 - c,  h2),    # top-right after cut
            (-w2 + c,  h2),    # top-left after cut
            (-w2,  h2 - c),    # down left side to start of chamfer
        ]
    
        profile = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
        )
    
        # --- Step 2: Extrude to create the tile ---
        result = profile.extrude(thickness)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - width) < TOL, f"Overall X: expected {width}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Overall Y: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        # Extrude direction/placement: should run from z=0..thickness
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"Z max: expected {thickness}, got {bb.zmax}"
    
        # Centered in X/Y
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0.0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0.0, got {(bb.ymin + bb.ymax)/2.0}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Planar faces: extruded hexagon -> 6 side faces + top + bottom = 8 planar faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 8, f"Planar faces: expected 8 (6 sides + top + bottom), got {plane_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Top perimeter should have 6 linear edges; easiest: count edges belonging to top face
        top_edges = result.faces(">Z").edges().size()
        assert top_edges == 6, f"Top face edges: expected 6, got {top_edges}"
    
        # Volume check:
        # Shape area = rectangle area - 2*(1/2*c*c) = w*h - c^2
        expected_area = width * height - c ** 2
        expected_vol = expected_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00681547/gpt_generated.stl')
