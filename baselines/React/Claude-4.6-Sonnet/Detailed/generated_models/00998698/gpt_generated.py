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
        # Parameters
        rect_w = 0.5        # length along X
        rect_h = 0.433013   # length along Y
        slab_thickness = 0.125
        hex_diameter = 0.5
        hex_radius = hex_diameter / 2  # 0.25
        leg_length = 0.75
    
        # Corner cut size for octagon
        # Cut small right-angle triangles from corners
        # Use a cut of about 0.05 units (isoceles right triangle with legs = cut_size)
        cut_size = 0.05
    
        # Build the octagonal profile by starting with rectangle and cutting corners
        # Rectangle corners at (±rect_w/2, ±rect_h/2)
        hw = rect_w / 2   # 0.25
        hh = rect_h / 2   # 0.2165065
    
        # Octagon vertices (going around, cutting each corner)
        # Bottom-left corner: (-hw, -hh) -> cut triangle with legs cut_size
        # Bottom-right corner: (hw, -hh)
        # Top-right corner: (hw, hh)
        # Top-left corner: (-hw, hh)
    
        pts = [
            (-hw + cut_size, -hh),
            (hw - cut_size, -hh),
            (hw, -hh + cut_size),
            (hw, hh - cut_size),
            (hw - cut_size, hh),
            (-hw + cut_size, hh),
            (-hw, hh - cut_size),
            (-hw, -hh + cut_size),
        ]
    
        # Create the octagonal slab
        slab = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(slab_thickness)
        )
    
        # The top face of the slab is at z = slab_thickness
        # Place hexagons symmetrically on opposite ends along X axis
        # Centers at (±(hw - hex_radius * something), 0, slab_thickness)
        # The hexagons should be at opposite ends of the surface
        # Place centers at x = ±(hw/2) approximately, but let's use ±(rect_w/4)
        # Actually "opposite ends" means near x = +hw and x = -hw
        # Let's place them at x = ±(hw - 0) = ±0.25 but that's at the edge
        # Better: place at x = ±(rect_w/4) = ±0.125 so they fit within the surface
        # Actually with hex diameter 0.5 and rect width 0.5, centers should be at x=±0.125
        # so the hexagons span from x=-0.375 to x=0.375 which is wider than the rect
        # Let me place them at x = ±(rect_w/4) = ±0.125
    
        hex_x_offset = rect_w / 4  # 0.125
    
        # Create hexagons on top face and extrude downward (outward = away from slab top)
        # Since it's an inverted desk, legs go downward (negative Z from slab bottom)
        # But "extrude outwards" from the surface means downward (below z=0)
    
        # Add hexagonal legs extruding downward from the bottom face (z=0)
        # Or from the top face going up? "inverted desk" - legs point down
        # "extrude outwards by 0.75" - outward from the horizontal surface
        # For an inverted desk, the surface is on top and legs hang down
        # So hexagons on bottom face (z=0) extruded downward
    
        # Let's put hexagons on the bottom face (z=0) and extrude downward
        leg1 = (
            cq.Workplane("XY")
            .center(hex_x_offset, 0)
            .polygon(6, hex_diameter)
            .extrude(-leg_length)  # extrude downward
        )
    
        leg2 = (
            cq.Workplane("XY")
            .center(-hex_x_offset, 0)
            .polygon(6, hex_diameter)
            .extrude(-leg_length)  # extrude downward
        )
    
        # Combine slab with legs
        result = slab.union(leg1).union(leg2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00998698/gpt_generated.stl')
