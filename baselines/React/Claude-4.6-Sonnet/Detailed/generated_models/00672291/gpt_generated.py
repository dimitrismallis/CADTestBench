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
        # Dimensions
        length = 0.75       # extrusion depth (along Z)
        main_width = 0.015  # thickness of the main vertical stem
        main_height = 0.3   # height of the main vertical stem
        ext_width = 0.15    # width of the top horizontal extension
        ext_height = main_width  # height of top extension = 0.015
    
        # Draw L-shape cross-section in XY plane
        # The L consists of:
        #   - Vertical stem: from (0,0) to (main_width, main_height)
        #   - Horizontal top extension: from (0, main_height - ext_height) to (ext_width, main_height)
        #
        # Vertices of the L-shape (going counter-clockwise):
        # (0, 0) -> bottom-left of stem
        # (main_width, 0) -> bottom-right of stem
        # (main_width, main_height - ext_height) -> where stem meets extension (inner corner)
        # (ext_width, main_height - ext_height) -> right side of extension bottom
        # (ext_width, main_height) -> top-right of extension
        # (0, main_height) -> top-left
        # close back to (0, 0)
    
        pts = [
            (0, 0),
            (main_width, 0),
            (main_width, main_height - ext_height),
            (ext_width, main_height - ext_height),
            (ext_width, main_height),
            (0, main_height),
        ]
    
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .close()
            .extrude(length)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00672291/gpt_generated.stl')
