# first_part.py - builds a 60x40x10mm mounting plate with a centered 10mm hole
# Run inside FreeCAD's Python console:  exec(open(r"C:\Users\madhu\Documents\first_part.py").read())
import FreeCAD as App
import Part, Sketcher

doc = App.newDocument("FirstPart")
body = doc.addObject('PartDesign::Body', 'Body')

# --- 1) Base profile: 60 x 40 rectangle on the XY plane ---
sk = body.newObject('Sketcher::SketchObject', 'BaseSketch')
sk.addGeometry(Part.LineSegment(App.Vector(0, 0, 0),  App.Vector(60, 0, 0)),  False)
sk.addGeometry(Part.LineSegment(App.Vector(60, 0, 0), App.Vector(60, 40, 0)), False)
sk.addGeometry(Part.LineSegment(App.Vector(60, 40, 0),App.Vector(0, 40, 0)),  False)
sk.addGeometry(Part.LineSegment(App.Vector(0, 40, 0), App.Vector(0, 0, 0)),   False)
# stitch the four lines into a closed loop (end of one = start of next)
sk.addConstraint(Sketcher.Constraint('Coincident', 0, 2, 1, 1))
sk.addConstraint(Sketcher.Constraint('Coincident', 1, 2, 2, 1))
sk.addConstraint(Sketcher.Constraint('Coincident', 2, 2, 3, 1))
sk.addConstraint(Sketcher.Constraint('Coincident', 3, 2, 0, 1))
# pin to origin + exact dimensions (fully constrained)
sk.addConstraint(Sketcher.Constraint('Coincident', 0, 1, -1, 1))   # corner -> origin
sk.addConstraint(Sketcher.Constraint('DistanceX', 0, 1, 0, 2, 60)) # width  = 60
sk.addConstraint(Sketcher.Constraint('DistanceY', 1, 1, 1, 2, 40)) # height = 40
doc.recompute()

# --- 2) Pad the profile up 10mm into a solid ---
pad = body.newObject('PartDesign::Pad', 'Pad')
pad.Profile = sk
pad.Length = 10
doc.recompute()

# --- 3) Hole sketch: a 10mm circle (r=5) centered on the plate ---
hole = body.newObject('Sketcher::SketchObject', 'HoleSketch')
hole.addGeometry(Part.Circle(App.Vector(30, 20, 0), App.Vector(0, 0, 1), 5), False)
hole.addConstraint(Sketcher.Constraint('Radius', 0, 5))
hole.addConstraint(Sketcher.Constraint('DistanceX', -1, 1, 0, 3, 30))  # center 30 from origin in X
hole.addConstraint(Sketcher.Constraint('DistanceY', -1, 1, 0, 3, 20))  # center 20 from origin in Y
doc.recompute()

# --- 4) Pocket the circle all the way through the plate ---
pocket = body.newObject('PartDesign::Pocket', 'Pocket')
pocket.Profile = hole
pocket.Type = 'ThroughAll'
pocket.Reversed = True            # cut upward, through the padded material
doc.recompute()

# fit the view if a GUI is present
try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass

print("Done. Volume (mm^3):", round(body.Shape.Volume, 1))
