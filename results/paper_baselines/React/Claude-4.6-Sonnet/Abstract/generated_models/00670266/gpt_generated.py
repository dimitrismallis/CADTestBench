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
        # Tag dimensions
        width = 40.0
        height = 60.0
        thickness = 3.0
        corner_radius = 8.0  # radius for rounded top corners
    
        # Hole parameters
        hole_diameter = 5.0
        hole_offset_from_top = 8.0  # distance from top edge to hole center
    
        # Build the tag profile using lines and arcs
        # The tag is centered at origin in XY plane
        # Bottom corners are sharp, top corners are rounded
    
        hw = width / 2.0   # half width
        hh = height / 2.0  # half height
        r = corner_radius
    
        # Profile points (going counterclockwise from bottom-left):
        # Bottom-left corner (sharp)
        # Bottom-right corner (sharp)
        # Right side up to start of top-right arc
        # Top-right rounded corner arc
        # Top edge to start of top-left arc
        # Top-left rounded corner arc
        # Left side back down
    
        tag_profile = (
            cq.Workplane("XY")
            .moveTo(-hw, -hh)                          # bottom-left
            .lineTo(hw, -hh)                           # bottom edge
            .lineTo(hw, hh - r)                        # right side up to arc start
            .threePointArc((hw - r, hh), (0, hh))     # top-right arc through top-center... 
            # Actually need to do two separate arcs for left and right top corners
        )
    
        # Let me redo this more carefully with two separate arcs
        # Top-right arc: from (hw, hh-r) curving to (hw-r, hh)
        # Top-left arc: from (-(hw-r), hh) curving to (-hw, hh-r)
    
        tag_profile = (
            cq.Workplane("XY")
            .moveTo(-hw, -hh)                                    # bottom-left
            .lineTo(hw, -hh)                                     # bottom edge →
            .lineTo(hw, hh - r)                                  # right side ↑
            .threePointArc((hw - r * (1 - math.cos(math.pi/4)),
                            hh - r + r * math.sin(math.pi/4) + r*(1-math.cos(math.pi/4))/1,
                            ), 
                           (hw - r, hh))                         # top-right arc
            .lineTo(-(hw - r), hh)                               # top edge →
            .threePointArc((-hw + r * (1 - math.cos(math.pi/4)),
                            hh - r + r * math.sin(math.pi/4) + r*(1-math.cos(math.pi/4))/1,
                            ),
                           (-hw, hh - r))                        # top-left arc
            .lineTo(-hw, -hh)                                    # left side ↓
            .close()
        )
    
        # This arc math is getting complicated. Let me use a simpler approach with threePointArc
        # The midpoint of a 90-degree arc of radius r:
        # For top-right corner centered at (hw-r, hh-r):
        # Start: (hw, hh-r), End: (hw-r, hh)
        # Midpoint at 45 degrees: center + r*(cos45, sin45) = (hw-r + r/sqrt2, hh-r + r/sqrt2)
    
        mid_x_right = (hw - r) + r * math.cos(math.pi / 4)
        mid_y_right = (hh - r) + r * math.sin(math.pi / 4)
    
        mid_x_left = -(hw - r) - r * math.cos(math.pi / 4)
        mid_y_left = (hh - r) + r * math.sin(math.pi / 4)
    
        tag_profile = (
            cq.Workplane("XY")
            .moveTo(-hw, -hh)                           # bottom-left
            .lineTo(hw, -hh)                            # bottom edge
            .lineTo(hw, hh - r)                         # right side up
            .threePointArc((mid_x_right, mid_y_right), (hw - r, hh))   # top-right arc
            .lineTo(-(hw - r), hh)                      # top edge
            .threePointArc((mid_x_left, mid_y_left), (-hw, hh - r))    # top-left arc
            .lineTo(-hw, -hh)                           # left side down
            .close()
        )
    
        # Extrude the profile
        tag = tag_profile.extrude(thickness)
    
        # Add circular hole near the top, centered horizontally
        hole_y = hh - hole_offset_from_top
    
        tag = (
            tag
            .faces(">Z")
            .workplane()
            .center(0, hole_y)
            .circle(hole_diameter / 2)
            .cutThruAll()
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670266/gpt_generated.stl')
