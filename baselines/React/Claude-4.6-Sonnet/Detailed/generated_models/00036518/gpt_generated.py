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
        # Cylinder parameters
        diameter = 0.375
        radius = diameter / 2  # 0.1875
        height = 0.691189
    
        # The cutting plane parameters
        # At the top, the cut leaves 0.208765 units of material along the top
        # The cut goes from one edge at the base to a position at the top
        # then angles down to the opposite side at the base
    
        top_length = 0.208765  # length along top where cut intersects
    
        # The cutting plane is defined by:
        # - At z=0 (base): x = +radius (right edge of cylinder)
        # - At z=height (top): x = radius - top_length = 0.1875 - 0.208765 = -0.021265
        # This means the cut plane tilts from right-at-base to slightly-left-at-top
    
        # x position of cut at top
        x_top = radius - top_length  # = 0.1875 - 0.208765 = -0.021265
        x_base = radius  # = 0.1875
    
        # Create the cylinder
        cylinder = cq.Workplane("XY").cylinder(height, radius)
    
        # The cylinder is centered at origin by default (z from -height/2 to +height/2)
        # Let's work with it centered, so z goes from -height/2 to +height/2
        z_bottom = -height / 2
        z_top = height / 2
    
        # The cutting plane passes through:
        # P1: (x_base, -large, z_bottom) = (0.1875, -large, z_bottom)
        # P2: (x_base, +large, z_bottom) = (0.1875, +large, z_bottom)  
        # P3: (x_top, -large, z_top) = (-0.021265, -large, z_top)
        # P4: (x_top, +large, z_top) = (-0.021265, +large, z_top)
    
        # Create a cutting solid - a large box that represents the material to remove
        # The cutting solid is on the +X side of the cutting plane
    
        # The cutting plane normal can be computed from the plane's orientation
        # The plane goes from (x_base, y, z_bottom) to (x_top, y, z_top)
        # Direction along the plane in XZ: (x_top - x_base, 0, z_top - z_bottom)
        # = (-0.021265 - 0.1875, 0, height) = (-0.208765, 0, 0.691189)
        # Normal to this in XZ plane (rotate 90°): (0.691189, 0, 0.208765) (pointing to +X side)
    
        # I'll create the cutting solid as a polygon extruded in Y
        # The polygon in XZ plane defines the region to cut away
    
        # The region to remove is to the right of the cutting plane
        # At z_bottom: from x_base to +infinity (right side)
        # At z_top: from x_top to +infinity (right side)
    
        # Create a large cutting prism
        large = 1.0  # large enough to cover the cylinder
    
        # Points of the cutting polygon in XZ plane (the region to remove)
        # Going around: 
        # (x_base, z_bottom) -> (large, z_bottom) -> (large, z_top) -> (x_top, z_top) -> back
    
        cut_pts_xz = [
            (x_base, z_bottom),
            (large, z_bottom),
            (large, z_top),
            (x_top, z_top),
        ]
    
        # Create the cutting solid by extruding this profile in Y direction
        # Use the XZ plane (Y is the extrusion direction)
        cut_solid = (
            cq.Workplane("XZ")
            .moveTo(cut_pts_xz[0][0], cut_pts_xz[0][1])
            .lineTo(cut_pts_xz[1][0], cut_pts_xz[1][1])
            .lineTo(cut_pts_xz[2][0], cut_pts_xz[2][1])
            .lineTo(cut_pts_xz[3][0], cut_pts_xz[3][1])
            .close()
            .extrude(large * 2)
        )
    
        # The extrude goes in +Y by default from XZ plane
        # We need it centered in Y, so translate by -large
        cut_solid = cut_solid.translate((0, -large, 0))
    
        # Subtract the cutting solid from the cylinder
        result = cylinder.cut(cut_solid)
    
        # Now rotate for proper orientation
        # Rotate 90 degrees around X axis to stand upright (if needed)
        # The cylinder is already along Z axis, which is standard
        # Apply a rotation to orient properly as described
        result = result.rotateAboutCenter((0, 1, 0), 90)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00036518/gpt_generated.stl')
