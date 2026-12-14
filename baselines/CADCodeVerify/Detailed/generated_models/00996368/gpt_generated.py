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
        rect_w = 0.399631
        rect_h = 0.091591
        extrude_h = 0.133054
    
        # Semi-hexagon parameters
        semihex_len = (2/3) * rect_w  # Along X
        semihex_max_w = 0.188808      # Along Y (height of hexagon)
    
        # Calculate the side length of the hexagon so that its width (distance between two parallel sides) is semihex_max_w
        # For a regular hexagon, width = 2 * side * cos(30°) = side * sqrt(3)
        hex_side = semihex_max_w / math.sqrt(3)
    
        # The semi-hexagon will be constructed as 4 points: start at (0,0), up to (0,rect_h), then along the top edge for semihex_len,
        # then the semi-hexagon above the top edge, then back down to the rectangle.
    
        # Rectangle lower left at (0,0)
        # Rectangle upper left at (0, rect_h)
        # Rectangle upper right at (rect_w, rect_h)
        # Rectangle lower right at (rect_w, 0)
    
        # Semi-hexagon: attach to top edge from (0, rect_h) to (semihex_len, rect_h)
        # The semi-hexagon will be constructed above this segment.
    
        # Compute the 4 points of the semi-hexagon (3 vertices above, plus the two ends)
        # The base of the semi-hexagon is from (0, rect_h) to (semihex_len, rect_h)
        # The center of the hexagon is at the midpoint of this base, at y = rect_h + (semihex_max_w/2)
        base_mid_x = semihex_len / 2
        base_mid_y = rect_h
    
        # The 3 top points of the semi-hexagon
        # The center of the hexagon is at (base_mid_x, rect_h + semihex_max_w/2)
        hex_cx = base_mid_x
        hex_cy = rect_h + semihex_max_w/2
    
        # The three top points are at angles: 150°, 90°, 30° from the center, radius = hex_side
        angles_deg = [150, 90, 30]
        points = []
        for angle in angles_deg:
            rad = math.radians(angle)
            x = hex_cx + hex_side * math.cos(rad)
            y = hex_cy + hex_side * math.sin(rad)
            points.append((x, y))
        p1, p2, p4 = points  # left, top, right
    
        # Now, build the wire: start at (0,0), up to (0,rect_h), then to p1, p2, p4, then to (semihex_len, rect_h), then along the rectangle top to (rect_w, rect_h), down to (rect_w, 0), and back to (0,0)
    
        wire_pts = [
            (0, 0),                # lower left
            (0, rect_h),           # upper left
            p1,                    # semihex left
            p2,                    # semihex top
            p4,                    # semihex right
            (semihex_len, rect_h), # end of semihex base
            (rect_w, rect_h),      # upper right
            (rect_w, 0),           # lower right
            (0, 0)                 # close
        ]
    
        # Build the sketch
        s = (
            cq.Sketch()
            .polygon(wire_pts)
        )
    
        # Extrude
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_h)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00996368/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00996368/gpt_generated.step')
