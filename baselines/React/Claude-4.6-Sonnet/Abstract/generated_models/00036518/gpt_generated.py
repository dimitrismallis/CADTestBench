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
        radius = 10
        diameter = 2 * radius
        height = 2 * diameter  # height = 40, diameter = 20
    
        # Create the base cylinder centered at origin in Z
        # Cylinder goes from z=0 to z=height
        cylinder = cq.Workplane("XY").cylinder(height, radius, centered=(True, True, False))
    
        # We want to remove 1/3rd of the material with an angled slice.
        # The cutting plane passes through:
        #   - (x = +R, z = H)   → top of the +X side
        #   - (x = -R, z = H/3) → 1/3 height on the -X side
        # This means the average cut height = (H + H/3)/2 = 2H/3
        # Volume remaining = 2H/3 * pi*R^2 = 2/3 of original → removes 1/3 ✓
    
        # The cutting plane: z = 2H/3 + H*x/(3R)
        # Normal vector to this plane (pointing upward/outward from removed region):
        # From plane equation: H*x/(3R) - z + 2H/3 = 0
        # Normal: (H/(3R), 0, -1) → normalized
    
        H = height  # 40
        R = radius  # 10
    
        # Angle of the cutting plane with respect to horizontal:
        # tan(angle) = (H - H/3) / (2R) = (2H/3) / (2R) = H/(3R)
        # angle = atan(H/(3R)) = atan(40/30) = atan(4/3)
        angle_rad = math.atan(H / (3 * R))  # atan(4/3) ≈ 53.13°
        angle_deg = math.degrees(angle_rad)
    
        # Create a large cutting box
        # The box will be rotated about the Y axis to create the angled cut
        # The cutting plane passes through the point (0, 0, 2H/3) at the center
        # We'll create a box above the cutting plane and subtract it
    
        # The cutting box: large enough to cover the cylinder
        # Center the box at the midpoint of the removed region
        # The removed region is above the cutting plane
    
        # Strategy: Create a large box, rotate it so its bottom face aligns with the cutting plane,
        # position it to cover the top 1/3rd region, then subtract from cylinder
    
        # The cutting plane passes through center point (0, 0, 2*H/3)
        # The plane tilts: at x=+R it's at z=H, at x=-R it's at z=H/3
        # Tilt angle about Y axis: the plane rises as x increases
        # Rise = H - H/3 = 2H/3 over distance 2R
        # So tilt angle = atan((2H/3)/(2R)) = atan(H/(3R))
    
        # Create a cutting box large enough
        box_size = 4 * R  # 40mm, larger than cylinder diameter
        box_height = H  # tall enough
    
        # The cutting box bottom face should align with the cutting plane
        # We'll place the box centered at (0, 0, 2H/3 + box_height/2) then rotate
    
        # Actually, let's use a simpler approach:
        # Create a box that starts at z=0 and goes up to z=H*2
        # Then rotate it about Y axis by the tilt angle
        # Position it so the bottom-left corner is at the right place
    
        # Cutting solid approach:
        # 1. Create a large box above the cutting plane
        # 2. The box's bottom face IS the cutting plane
    
        # The cutting plane passes through (0, 0, 2H/3) with normal (H/(3R), 0, -1) normalized
        # Let's use CadQuery's split or a rotated box
    
        # Create a box that will be our cutter
        # Box dimensions: wider than cylinder, tall enough
        cutter_length = 3 * diameter  # 60mm along X
        cutter_width = 3 * diameter   # 60mm along Y  
        cutter_height = H             # 40mm tall
    
        # The cutter box: we want its bottom face to be the cutting plane
        # Place it initially with bottom at z=0, centered at origin
        # Then rotate about Y axis by angle_deg
        # Then translate so the cutting plane passes through the right points
    
        # After rotation by angle_deg about Y axis (at origin):
        # The bottom face of the box (originally at z=0) becomes tilted
        # A point at (x, y, 0) on the bottom face maps to:
        # x' = x*cos(angle) + 0*sin(angle) = x*cos(angle)  [rotation about Y]
        # Wait, rotation about Y: x' = x*cos - z*sin, z' = x*sin + z*cos
        # For bottom face points (z=0): x' = x*cos(angle), z' = x*sin(angle)
    
        # We want the bottom face after rotation to match z = 2H/3 + H*x/(3R)
        # The slope is H/(3R) = tan(angle_rad) ✓
    
        # After rotating the box (bottom at z=0, centered at x=0) by angle_deg about Y:
        # The bottom face passes through origin (0,0,0)
        # But we want it to pass through (0, 0, 2H/3)
        # So we need to translate up by 2H/3 after rotation
    
        # But we also need the cutter to be ABOVE the cutting plane (to remove the top portion)
        # So the cutter box should extend upward from the cutting plane
    
        # Let's build the cutter:
        # - Box with bottom at z=0, extending up to z=cutter_height
        # - Centered at (0, 0, cutter_height/2) initially
        # - Rotate about Y axis by -angle_deg (tilt so +X side goes up)
        # - Then translate up by 2H/3
    
        # The cutting plane tilts: +X side is higher
        # So we rotate the box so its bottom tilts up toward +X
        # Rotation about Y by +angle_deg: x stays, z increases with x
        # This means the bottom face at x=+R will be at z = R*sin(angle_deg) after rotation
        # And at x=-R will be at z = -R*sin(angle_deg)
    
        # We want: at x=+R, z=H; at x=-R, z=H/3
        # Difference = 2H/3, span = 2R → slope = H/(3R) = tan(angle_rad) ✓
        # Midpoint at x=0: z = 2H/3
    
        # After rotation by angle_rad about Y, the bottom face at x=0 is at z=0
        # Translate by (0, 0, 2H/3) to bring midpoint to 2H/3
    
        # Create the cutter as a Workplane box, then transform
        cutter = (
            cq.Workplane("XY")
            .box(cutter_length, cutter_width, cutter_height, centered=(True, True, False))
            .rotate((0, 0, 0), (0, 1, 0), angle_deg)
            .translate((0, 0, 2 * H / 3))
        )
    
        # Subtract the cutter from the cylinder
        result = cylinder.cut(cutter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00036518/gpt_generated.stl')
