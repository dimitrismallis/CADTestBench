import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    side = 0.32592
    thickness = 0.023387

    # Define the outline: square with a right triangle attached to the top
    # Square: (0,0), (side,0), (side,side), (0,side)
    # Triangle attached to top: (0,side), (side,side), (side,side+side)
    outline_pts = [
        (0, 0),                # Bottom-left of square
        (side, 0),             # Bottom-right of square
        (side, side),          # Top-right of square
        (side, side + side),   # Top of triangle
        (0, side),             # Top-left of square (and triangle)
        (0, 0)                 # Close the shape
    ]

    # Create the sketch and extrude
    s = cq.Sketch().polygon(outline_pts)
    result = cq.Workplane("XY").placeSketch(s).extrude(thickness)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00672359/gpt_generated.stl')