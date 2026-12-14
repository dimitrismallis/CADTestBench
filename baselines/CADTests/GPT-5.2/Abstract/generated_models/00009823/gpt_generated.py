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
        # Regular hexagon prism, centered at origin
        across_flats = 30.0   # distance between two opposite sides
        thickness = 10.0      # extrusion height along +Z
    
        # Derived: for a regular hexagon, apothem a = across_flats/2
        # and circumradius R = a / cos(pi/6) = a / (sqrt(3)/2)
        a = across_flats / 2.0
        R = a / (math.sqrt(3) / 2.0)
    
        # --- Step 1: Create hexagon profile on XY plane ---
        # CadQuery polygon() takes diameter across vertices (i.e., 2*R)
        hex_profile = cq.Workplane("XY").polygon(6, 2.0 * R)
    
        # --- Step 2: Extrude to form a prism ---
        result = hex_profile.extrude(thickness)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: for pointy-top orientation created by polygon(), max Y should be R*sqrt(3)/2? Actually for hex with a vertex at +Y,
        # overall extents in X and Y are both 2*R (rotated). But CadQuery polygon starts at angle=0 along +X (vertex at +X),
        # so xlen = 2*R, ylen = 2*R*sin(60)=sqrt(3)*R = across_flats
        expected_xlen = 2.0 * R
        expected_ylen = across_flats
        expected_zlen = thickness
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X: expected {expected_xlen:.3f}, got {bb.xlen:.3f}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y: expected {expected_ylen:.3f}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z: expected {expected_zlen:.3f}, got {bb.zlen:.3f}"
    
        # Centering: should be centered in X/Y, and from z=0..thickness (since extrude goes +Z), center at z=thickness/2
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected 0, got {c.x:.4f}"
        assert abs(c.y) < TOL, f"Center Y: expected 0, got {c.y:.4f}"
        assert abs(c.z - thickness/2.0) < TOL, f"Center Z: expected {thickness/2.0:.3f}, got {c.z:.4f}"
    
        # Faces: 6 side faces + top + bottom = 8
        assert result.faces().size() == 8, f"Face count: expected 8, got {result.faces().size()}"
    
        # Top face outer wire has 6 edges (hexagon)
        top_face = result.faces(">Z").val()
        top_edges = top_face.outerWire().Edges()
        assert len(top_edges) == 6, f"Top outer wire edges: expected 6, got {len(top_edges)}"
    
        # Volume: area(hex) * thickness. For regular hex with circumradius R: Area = (3*sqrt(3)/2)*R^2
        expected_area = (3.0 * math.sqrt(3.0) / 2.0) * (R ** 2)
        expected_vol = expected_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Side faces are planar and perpendicular to Z (vertical faces): should be 6
        assert result.faces("#Z").size() == 6, f"Vertical planar faces (#Z): expected 6, got {result.faces('#Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00009823/gpt_generated.stl')
