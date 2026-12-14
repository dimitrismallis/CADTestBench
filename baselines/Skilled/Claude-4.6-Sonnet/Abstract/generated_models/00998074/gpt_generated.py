
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    circle_radius = 10.0        # radius of the bulb circle
    rect_width = 6.0            # width of the rectangle stem
    rect_height = 42.0          # height ~7x width
    extrude_depth = 4.0         # small extrusion depth
    hole_radius = 1.5           # small hole near top of rectangle

    # The rectangle sits on top of the circle.
    # The bottom of the rectangle touches the circle at y=0 (circle center at origin).
    # We'll position the circle center at (0, 0) and the rectangle above it.

    # The rectangle bottom edge is at y = 0 (touching top of circle area)
    # Actually: bottom of rect touches the circle edge, so rect bottom at y = circle_radius
    # But the prompt says "bottom of rectangle touches the circle, but isn't fully merged"
    # We'll place the circle center at (0, 0), rect bottom at y = circle_radius (top of circle)
    # and rect extends upward.

    # For a closed sketch that forms one area:
    # We'll draw the outer profile as a single closed wire:
    # - The circle (bulb at bottom)
    # - The rectangle stem going up from the top of the circle
    # We'll use the Sketch API to combine them properly.

    # Half-width of rectangle
    hw = rect_width / 2.0

    # Circle center at origin (0, 0)
    # Rectangle: from y = circle_radius to y = circle_radius + rect_height
    rect_bottom = circle_radius
    rect_top = circle_radius + rect_height

    # Hole position: near top of rectangle
    hole_y = rect_top - rect_width * 1.2
    hole_x = 0.0

    # Build the closed profile using a wire path:
    # We trace the outline:
    # 1. Start at left side of rectangle bottom: (-hw, rect_bottom)
    # 2. Go up left side of rect to top-left: (-hw, rect_top)
    # 3. Go right across top: (hw, rect_top)
    # 4. Go down right side to bottom-right: (hw, rect_bottom)
    # 5. Arc along the circle from (hw, rect_bottom) around the bottom back to (-hw, rect_bottom)
    #    The circle has center (0,0) and radius circle_radius.
    #    Point (hw, rect_bottom) is on the circle if hw^2 + rect_bottom^2 == circle_radius^2
    #    That's only true for specific values. Instead, we go from (hw, rect_bottom) 
    #    down along the right side of the circle to the bottom and back up to (-hw, rect_bottom).

    # Check: the rectangle sides at x = ±hw intersect the circle at y = sqrt(r^2 - hw^2)
    # circle_radius=10, hw=3 => y_intersect = sqrt(100-9) = sqrt(91) ≈ 9.54
    # rect_bottom = circle_radius = 10, which is above the intersection point.
    # So the rectangle bottom corners are OUTSIDE the circle.
    # We need to connect the rectangle bottom corners to the circle tangentially or via the circle arc.

    # Better approach: place circle center lower so the rectangle bottom is at the circle's top
    # and the corners of the rectangle are on the circle.
    # For corners (±hw, rect_bottom) to be on the circle:
    # hw^2 + rect_bottom^2 = circle_radius^2 => not generally true.

    # Simplest approach: 
    # - Circle center at (0, 0)
    # - Rectangle bottom at y = 0 (center of circle), rect goes up
    # - The profile is: circle UNION rectangle, forming a closed shape
    # We'll draw it as: 
    #   Left rect side up, top rect edge, right rect side down, 
    #   then arc from right-bottom of rect around the circle bottom back

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00998074/gpt_generated.stl")