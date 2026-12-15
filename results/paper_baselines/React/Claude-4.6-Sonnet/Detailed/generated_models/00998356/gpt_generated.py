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
        # Key dimensions
        base = 1.19143
        height = 0.85714
        half_base = base / 2.0  # 0.595715
    
        # Corner rounding
        inner_r = 0.094286
        outer_r = 0.214604 / 2.0  # 0.107302
        fillet_r = outer_r  # rounding radius for bottom corners
    
        # Hole diameter
        hole_dia = 0.094286
        hole_r = hole_dia / 2.0
    
        # Extrusion height
        ext_h = 0.085714
    
        # Triangle vertices
        # Bottom-left: (-half_base, 0)
        # Bottom-right: (half_base, 0)
        # Top: (0, height)
    
        # The top corner is cut flat - we'll create a truncated triangle
        # The flat cut at the top - let's cut at a small distance from the apex
        # Based on the description "positioned at a height of approximately 0.85714 units from the base"
        # This seems like the full height, so the cut is very near the top
        # Let's interpret: the flat edge IS at the top, meaning we truncate the apex
        # A reasonable truncation: cut at height = height - small_amount
        # Let's use a truncation that creates a flat edge of reasonable size
    
        # For an isosceles triangle, the sides go from (±half_base, 0) to (0, height)
        # Left side direction: from (-half_base, 0) to (0, height)
        # Right side direction: from (half_base, 0) to (0, height)
    
        # Let's truncate at some height h_cut from base
        # At height h_cut, the width = base * (1 - h_cut/height)
        # Let's use a small truncation, say h_cut = height - 0.05
        h_cut = height - 0.05  # truncation height
        half_width_at_cut = half_base * (1 - h_cut / height)
    
        # Create the profile using a sketch
        # Points of truncated triangle (going counterclockwise):
        # Bottom-left: (-half_base, 0)
        # Bottom-right: (half_base, 0)  
        # Top-right: (half_width_at_cut, h_cut)
        # Top-left: (-half_width_at_cut, h_cut)
    
        # Build the 2D profile
        pts = [
            (-half_base, 0),
            (half_base, 0),
            (half_width_at_cut, h_cut),
            (-half_width_at_cut, h_cut),
        ]
    
        # Create the profile as a closed wire
        profile = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .close()
        )
    
        # Extrude
        solid = profile.extrude(ext_h)
    
        # Fillet the bottom edges (vertical edges at bottom corners)
        # The bottom corners are at z=0 to z=ext_h
        # We need to fillet the vertical edges at the bottom corners
        solid = solid.edges("|Z").edges("<Y").fillet(fillet_r)
    
        # Add holes near each corner
        # Bottom-left hole
        hole_offset = 0.12  # offset from corner
    
        # Bottom-left corner hole position
        bl_x = -half_base + hole_offset
        bl_y = hole_offset
    
        # Bottom-right corner hole position  
        br_x = half_base - hole_offset
        br_y = hole_offset
    
        # Top hole position (near the flat top edge)
        top_x = 0
        top_y = h_cut - hole_offset
    
        solid = (
            solid
            .faces(">Z").workplane()
            .pushPoints([(bl_x, bl_y), (br_x, br_y), (top_x, top_y)])
            .hole(hole_dia)
        )
    
        # Cut rectangular section from top flat edge
        rect_w = half_width_at_cut * 1.5
        rect_h_cut = 0.03
        solid = (
            solid
            .faces(">Z").workplane()
            .center(0, h_cut - rect_h_cut/2)
            .rect(rect_w * 2, rect_h_cut)
            .cutBlind(-ext_h)
        )
    
        # Cut cylindrical hole near base center
        cyl_r = 0.05
        solid = (
            solid
            .faces(">Z").workplane()
            .center(0, 0.15)
            .hole(cyl_r * 2)
        )
    
        # Rotate and translate to final position
        # Rotate 90 degrees around X axis to stand upright, then translate
        result = (
            solid
            .rotate((0, 0, 0), (1, 0, 0), 90)
            .translate((0, 0, ext_h / 2))
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00998356/gpt_generated.stl')
