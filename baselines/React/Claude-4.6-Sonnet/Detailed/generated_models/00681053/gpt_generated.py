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
        # Book parameters
        page_length = 0.46077   # X dimension (how far page extends from spine)
        page_width  = 0.75      # Y dimension (spine length)
        page_thick  = 0.048077  # Z dimension (thickness of page)
    
        # Opening angle: total angle between pages (obtuse, e.g. 150 degrees)
        # Each page is rotated half of that from the vertical
        total_angle_deg = 150.0
        half_angle_deg  = total_angle_deg / 2.0  # 75 degrees from vertical
    
        # Each page is a box. The spine edge is at x=0, y=0..page_width, z=0.
        # Page extends in +X direction before rotation.
        # We rotate around the Y-axis (spine) so the page tilts.
    
        # For the right page:
        # - Create box with spine edge at x=0
        # - Box goes from x=0 to x=page_length, z=0 to z=page_thick
        # - Rotate around Y-axis by -(90 - half_angle_deg) degrees
        #   so the page opens outward
    
        # Angle from horizontal: if total opening is 150 deg, each page is 75 deg from vertical
        # which means 15 deg from horizontal
        # Let's define: angle from horizontal plane = 90 - half_angle_deg
        angle_from_horiz = 90.0 - half_angle_deg  # = 15 degrees
    
        # Right page: rotated up by angle_from_horiz from horizontal (tilted right-upward)
        # Left page: mirror of right page
    
        # Create right page box
        # Spine at x=0, page extends in +X, thickness in +Z
        # After rotation by angle_from_horiz around Y-axis at x=0:
        # The page tilts so its outer edge goes down-right
    
        # Build right page: box from x=0..page_length, y=0..page_width, z=0..page_thick
        right_page = (
            cq.Workplane("XY")
            .box(page_length, page_width, page_thick, centered=False)
        )
    
        # Rotate right page around Y-axis by -angle_from_horiz (tilt right side down)
        # Rotation around Y-axis at origin (spine edge is at x=0, z=0)
        right_page = right_page.rotate((0, 0, 0), (0, 1, 0), -angle_from_horiz)
    
        # Build left page: same box but mirrored (extends in -X direction)
        # We'll create it extending in +X then mirror about YZ plane
        left_page = (
            cq.Workplane("XY")
            .box(page_length, page_width, page_thick, centered=False)
        )
    
        # Rotate left page around Y-axis by +angle_from_horiz (tilt left side down)
        left_page = left_page.rotate((0, 0, 0), (0, 1, 0), angle_from_horiz)
        # Mirror about YZ plane (negate X)
        left_page = left_page.mirror("YZ")
    
        # Combine both pages
        result = right_page.union(left_page)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00681053/gpt_generated.stl')
