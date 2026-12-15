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
        main_w = 60.0   # main rectangle width (X direction)
        main_h = 40.0   # main rectangle height (Y direction)
        tab_w  = 15.0   # tab (smaller rectangle) width (X direction, extending outward)
        tab_h  = 20.0   # tab height (Y direction)
        extrude_h = 10.0
        hole_r = 10.0   # circular hole radius
    
        # Build the puzzle piece profile using a sketch
        # Main rectangle centered at origin: x in [-30, 30], y in [-20, 20]
        # Left tab: x in [-30-15, -30] = [-45, -30], y in [-10, 10]
        # Right tab: x in [30, 30+15] = [30, 45], y in [-10, 10]
    
        # Use Sketch API to combine shapes
        sketch = (
            cq.Sketch()
            .rect(main_w, main_h)                          # main rectangle
            .push([(-main_w/2 - tab_w/2, 0)])              # left tab center
            .rect(tab_w, tab_h)                            # left tab
            .reset()
            .push([(main_w/2 + tab_w/2, 0)])               # right tab center
            .rect(tab_w, tab_h)                            # right tab
            .reset()
        )
    
        # Extrude the sketch
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(extrude_h)
        )
    
        # Add circular hole at center
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_r * 2)  # hole takes diameter
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997071/gpt_generated.stl')
