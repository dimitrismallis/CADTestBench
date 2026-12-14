import sys, os
import math
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    diameter = 0.374906
    height = 0.1875

    # Heart shape parameters
    r = diameter / 2
    lobe_dist = r * 0.9  # distance from center to lobe center (controls heart width)
    lobe_y = r * 0.9     # vertical offset for lobes (controls heart height)
    tip = (0, -r * 1.25) # tip of the heart

    # Centers of left and right lobes
    left_center = (-lobe_dist, lobe_y)
    right_center = (lobe_dist, lobe_y)

    # Top join point (where the two lobes meet)
    top_join = (0, lobe_y + r * 0.7)

    # Start sketch
    wp = cq.Workplane("XY")

    # Draw left lobe arc
    wp = wp.moveTo(*tip)
    wp = wp.threePointArc((-(lobe_dist + r), lobe_y), left_center)
    wp = wp.radiusArc((0, lobe_y + r * 0.7), r, True)

    # Draw right lobe arc
    wp = wp.radiusArc(right_center, r, True)
    wp = wp.threePointArc((lobe_dist + r, lobe_y), tip)
    wp = wp.close()

    # Extrude and center vertically
    solid = wp.extrude(height).translate((0, 0, -height / 2))
    return solid

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00857821/gpt_generated.stl')