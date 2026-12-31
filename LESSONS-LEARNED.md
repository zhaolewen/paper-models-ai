# Feedback and lessons learned

What we learned from really building the models. Add a new entry at the top of the build log after each build, and move what is useful for other models into the general lessons.

## General lessons

Use these when designing any new model.

**Body and tubes**
- Round bodies are rolled, not folded. Don't print long fold lines round a tube.
- Use a few long tubes instead of many short bands. Every joint is work.
- Don't join soft tubes with rows of small flaps only.
- Rolled tubes never get exactly the calculated size. Don't count on a ring or tube that must fit another one by itself: roll the second part round the first, or inside it, and only then close its seam (learned from building the Long-Wing Glider).
- Inside supports must have the shape the body really gets. A ring with corners doesn't fit a rolled body.
- Print a mark on both sides of each joint, so that it is clear how the parts line up.
- A glue flap must end before the next fold line.
- Draw openings on every layer that has to be cut, also on the hidden ones.

**Wings and tails**
- Draw the exact place of every part that is glued on, with its name. Nobody should have to place a wing by feeling.
- Wings need a structure of their own that goes through the body. Gluing them to a soft body is not enough.
- A fin or other upright part must go into the body and be fixed inside. Flaps on the surface are not enough.
- Flat parts such as tails need extra layers inside, especially with thin paper.
- Show where every closing flap ends, on the side where the glue goes. That line gives a wing its shape. Print crosses to prick through with a pin (learned from building the Long-Wing Glider).
- Give a tapered wing a paper gauge: an opening with the right shape that fits at one marked line.
- A mark must say what it is for, on the part itself. A bare + can be read as "put glue here".
- Keep spars simple: a T with three folds. Many narrow folds are hard to make, and strips under about 3 mm can't be folded.

**Models that glide** (from calculation; tested so far only with the Long-Wing Glider)
- Bigger is not automatically better. With the same paper, a bigger plane is heavier in step with its wing area, so it flies about as fast, but it is floppier and needs more structure.
- A small plane can use lighter paper and needs less structure, but small building errors matter more.
- Choose the paper with the size: about 80 g for 35 cm, 100 g for a 40 cm jet, 120 g for 60 cm.
- Calculate the balance point and the clay for every model, and always print the balance test.
- 120 g paper flew well with 80 cm wingspan (learned from building the Long-Wing Glider).
- To stay in the air for long: long, narrow wings and little weight. Use a closed, stiff front half with a spar, and a single layer behind it.
- More wingspan soon helps very little: 1 m instead of 80 cm gives only about 10 % more time in the air, but the wing bends much more.
- A straight middle wing can slide through the body in one piece. Then there is no joint where the load is highest. The outer wings go up and keep the glider level.

**Cars** (from design, not yet tested)
- Let the inner wheel walls hold the axle tubes, so that the axles sit in the right place by themselves.
- Paper axles: a tube rolled round a pencil, turning in a glued square tube. No glue between them. The square tube also keeps the wheels away from the body.
- Hollow wheels: make the wheel as an open cup, fold the flaps of the axle open inside it, and glue the outer face on last. It locks the flaps.
- Frames inside a body get feet that go through slots in the floor and are glued underneath. Then nothing is glued blind.
- A rear wing rests on the inner layers of the fins. The flaps of the wing go between the two layers.
- Mirrors and other small parts: a hole with flaps that open behind it, not flaps on the surface.
- Close the body from below, with the last glue flaps under the floor and in the wheel openings, where a finger can press them.

**Doors and lids** (from design, not yet tested)
- Make a door or lid of two layers, folded over at one edge. Then the inside is printed too.
- Let it lie on the body and cover the edge of the opening by about 2 mm. Then it can't fall in, and small errors don't show.
- One fold is the hinge: its flap goes through the opening and is glued on the inside. The hinge must be one straight line, so keep that part of the body flat.
- Narrow pillars round an opening get a second layer inside. Glue it over the hinge flap, so that it holds the hinge too.
- Give wheel arches an inner wall. Otherwise you can look straight through the car.
- Test doors against the thin body panels too, not only against closed boxes, and try a pose that must fail.

**Holes and wheels** (learned from building the Fire Engine)
- No glue flap may end up behind a hole. Put the flap on the other side of that edge. `covered()` in `for-adults/shared/robot.py` finds such holes.
- Wheels are round, hollow ones too: roll the tyre strip into a ring without folds, give it many small flaps, and glue it between two round discs (`round_wheel` in `robot.py`).
- A window or glass roof that is one piece in real life is drawn as one piece. Mark the folds that cross it only at the edges, and say in the step to lay a ruler from mark to mark.

**Moving joints**
- A tube glued only at the edge of a hole, or a cap glued only on the end of a tube, falls off (learned from building Pip). Give the tube flaps on its ends that fold open like a flower, and glue those.
- Make a tube a few mm longer than the parts on it, so that the glue of the cap can't reach the part that must turn.
- Every hole needs a clear purpose. Say in the steps which parts are glued and which must turn.
- Never glue the part that must turn.

From design, not yet tested:
- Use one kind of tube for all joints, rolled round a pencil. It is easier than thin pegs, and one hole size fits everywhere.
- A joint that must hold a pose gets a smaller hole with six snips: the little tongues press on the tube. A part that must spin gets a plain hole.
- Lock a mast or spine between two parts: fold its flaps open under one part and glue the next part over them.
- Put modelling clay in the feet of a figure that has to stand.
- Sliding parts, such as a ladder: a tube in a tube with 1.5 mm of space, and a folded stop on each part so that they can't come apart. The two stops together must be clearly thicker than the gap, and each one alone clearly thinner. A toothpick through holes holds the length and the height.
- Simple rolling wheels: an axle tube that turns freely in the body, with the wheels glued on its open flaps.
- For elbows and knees: a narrow fork inside a wide fork, both with double ears. Put the pivot near the side that closes, so that it can bend past 90 degrees.
- Print the rolling direction and the length on every peg.
- Test the movement in the computer: turn every joint and check that no parts run into each other.

**Bikes** (from design, not yet tested)
- Make the frame as two side plates with bands between them, not as separate tubes glued end to end.
- Glue the wheel to its axle tube and let the tube turn in the frame. The holes are far apart there, so the wheel wobbles less than on a fixed axle.
- Check the steering at large angles: the corners of the fork can hit the down tube.
- The point of balance must lie well inside the part that carries the bike.

**Bases and stands** (from design, not yet tested)
- A base doesn't need cardboard: fold its edges down like a lid, and glue two folded square tubes under it.
- A mast: a folded square tube that goes through two holes, with its foot flaps glued on the outside, where you can see the mark.

**Masks** (from design, not yet tested)
- Hold a mask with paper straps that hook into each other with two slits. No string round the head of a child.
- A strap turns over when it goes to the other side of the head. Two glued straps with their slits in the same edge on the page therefore fit into each other; slits in opposite edges don't.
- Print several numbered places for the slit, and let people cut only the one that fits.
- Eye holes of about 40 x 28 mm, with 58 mm between their middles, fit most children. Leave room for the nose, and for the mouth if the mask covers it.

**Buildings and towers** (from design, not yet tested)
- Wide, flat boxes don't fit on A4 as a ring of four sides. Make them as a lid: a top with its four sides folded down.
- A tall spire: closed boxes glued on each other, each one as wide as the top of the box below.
- Build legs upside down on the plate above them, then turn everything over.
- Tunnels hold the walls of an arch in place: glue the walls on the flaps of the tunnels, starting at the feet.

**Figures that stand on a base** (learned from building the Sledge)
- Every foot needs a glue flap and a marked place on the base. Don't let a leg end in a bare edge.
- A double layer with its fold at the bottom, such as a runner, can be glued on its edge. That holds.

**Instructions**
- People start building without reading all the steps. Put the most important hint on the part itself, with its step number.

**Closing the model**
- Plan how the last part is closed. If you can't reach inside any more, make it a plug that slides in.
- No sticky tape. If a joint seems to need tape, the joint must be designed better.

**Using the pages**
- Long bent shapes with their bands attached waste a lot of paper. Draw the faces and the bands as separate parts.
- Small parts can lie inside the windows of big parts.

**Paper**
- Think about what happens if someone prints on 80 g paper, and say what will be different.
- Strong parts can be made by folding printing paper into many layers and gluing them.

## Build log

### Long-Wing Glider, version 1 (built on 120 g paper, feedback 2026-12-30)

Overall: it flies well, even in an apartment, with some clay in the nose.

| What happened | What we changed in version 2 |
|---|---|
| The joiner rings came out smaller than the inside of the body. The body tubes were not joined to each other directly, so each one got its own size and shape. | No separate rings in the body. There are 2 long tubes instead of 3, and the main body is closed round the end of the boom, so it always fits. The one ring left, in the nose, is closed inside the body. |
| The reinforcement round the wing openings helped a lot, but the thin tube did not keep its shape. Glue along the cut edge fixed it. | One lining goes over both sides and the top, and four folds keep the sides flat. The steps ask for glue along the whole cut edge. |
| It was not clear where to glue the lower side of the wing to get the right shape. The opening in the body helped for the middle wing, but the outer wings had nothing to compare with. | Small crosses to prick through give a glue line on the inside of all three wings. A paper gauge checks the shape of the outer wings in two places. |
| The spars were not glued into solid strips, because the steps were not read first. They stayed open like fans, and the wing still worked. | Spars with only three folds, like a T, that stand by themselves. |
| The outer spars could not be folded at the narrow end. | They end after 12 cm, where the wing is still 3 mm high. The skin alone is strong enough beyond that. |
| Building started without reading the steps. | Every part has its step number, and the spars say on the page how to fold them. |

Found while checking: the nose ring had no glue flaps for the nose tip, because its edges were too short. Version 2 has them.
To do in their next versions: the Twin-Tail Glider has the same missing flaps (parts A1 and A2), and the four older gliders still have loose joiner rings.
The preferred paper is now 120 g, because that is what flew well.

Version 2 was only looked at on paper, not built. Questions about it led to version 3:

| Question | What we changed in version 3 |
|---|---|
| Where to cut the lining of the body, and how to line it up? | The openings and folds are drawn on the lining too. Cut both parts, then lay the openings on each other. |
| The glue flap of the main body covered the first fold. | The flap is narrower and ends 1 to 2 mm before the fold. The folds are now exactly at the corners of the flat sides. |
| Are the + signs the place for the glue? | The flap and the steps now say it: they mark the line where the fold of the flap lies. The glue goes on the back of the flap. |
| Why does only the main body have folds? | The steps explain it: the sides must be flat where the wing goes through. The other tubes are rolled. |

Version 3 has not been built yet. Things to check in the next build:
- Does the body stay straight when the main body is closed round the boom?
- Is the glue line easy to transfer with a pin, and does the gauge fit at both lines?
- Do the T-spars stand by themselves while the glue dries?
- How much clay was needed, and how many seconds did it fly?

### Great Iron Tower, Little Iron Tower, Grand and Little Triumphal Arch, first versions (designed 2026-12-27, not built yet)

Things to check in the first build:
- Towers: does the spire stay straight, and are the boxes at the top still pleasant to fold?
- Great Iron Tower: do the four leaning legs meet both the plate above and the feet below?
- Arches: do the small flaps of the vaults go behind the walls easily?
- Grand Triumphal Arch: are the sculptures easy to cut out of double paper?

### Santa's Starlight Sledge, version 2 (built, feedback 2026-12-27)

Overall: good.

| What happened | What we changed in version 3 |
|---|---|
| The reindeer had no place for glue on their feet. The feet had to be folded a little to stick them on the snow. | A glue flap under each of the eight feet, and a marked place for each flap on the snow. |
| The sledge had no flaps for the snow either, but glue on the bottom edge of the runners held well. | The runners stay the same. The steps now say to glue them on that edge, and the marks on the snow are easier to see. |

### Fire Engine, version 1 (built, feedback 2026-12-27)

Overall: good, only small things to improve.

| What happened | What we changed in version 2 |
|---|---|
| On one side, the glue flap of the floor covered the two axle holes once the body was glued. | The flap is now on the side wall and is glued onto the floor, away from the holes. |
| The wheels had 16 straight sides, but nothing folded is glued to them. | The wheels are round, with one very short flat edge where they are folded double. |

The Police Car and the Ambulance have round wheels now, too. Their holes were already free.

The new check also finds flaps behind holes in models that are not changed yet: Pip the Robot (about 1 mm), Road Bike and Giant Mining Truck (about 2 mm), Triathlon Bike (up to 3 mm). Fix this in their next version.

### Pink Butterfly Mask and Beep the Robot Mask, first versions (designed 2026-12-27, not built yet)

Things to check in the first build:
- Do the slits stay hooked when the child moves, and does the range of 48 to 56 cm fit?
- Are the eye holes in the right place, and does the nose have enough room?
- Butterfly: do the wings and the feelers stay up on 160 g paper?
- Robot: does the nose flap move forward by itself, and is the strap comfortable above the ears?

### Big Earth and Moon, first version (designed 2026-12-31, not built yet)

- Making a globe bigger does not make it rounder. More gores do. At 1.5 times the size the gores can stay as wide as before, so there are 18 instead of 12, and 12 instead of 8 for the Moon.
- Parts that are too big for A4 are cut in two. The joints must not lie in the same place: the two layers of the disc have crossed seams, the four sides of the bracket have joints in four places, and beams lie under the seams of the base.
- To check in a real build: does the disc of four halves stay flat? Do the bracket and the 25 cm base stay straight with 120 g paper, or is 160 g needed?

### Earth and Moon, first version (designed 2026-12-31, not built yet)

- A globe is made of gores: pointed segments, joined at the equator. Near the equator there is no room for glue flaps between them. So a double disc inside has long flaps that lie behind the seams, up and down. The disc also keeps the globe round.
- The Earth turns with a sleeve round a fixed axle. Close the globe round the sleeve first and push the axle through last. Then the bracket can be one closed, stiff part.
- To check in a real build: do the seams close well between the disc flaps and the first small flaps? Can the small Moon (3.4 cm, 8 gores) still be glued? Does the arm turn without wobbling? Does the bracket carry the Earth without bending?

### Round wheels for three trucks (designed 2026-12-31, not built yet)

Wedge Pickup version 3, Giant Mining Truck version 2 and Ladder Truck version 2 now have the round wheels of the Electric Crossover. The rest of the parts and steps is the same, except:

- Ladder Truck: the wheels were closed boxes, glued on the open flaps of the axle. Now the flaps are locked inside the wheels.
- Giant Mining Truck: the axle caps of the dump body stuck 0.5 mm into the frame. They are smaller now. Two holes of the keel beam M are still partly behind a glue flap: move those flaps in the next version.

The questions below are still open for all three.

### Wedge Pickup, version 2 (designed 2026-12-27, not built yet)

Version 1 was never built. Version 2 uses the way of building of the Electric Crossover: front doors, a front lid with a tray, and a cabin.

Things to check in the first build:
- Does the pillar inside the door opening make the narrow frame stiff, and does it hold the hinge flap well?
- Can the cabin be pushed in from below, in front of the load bed?
- Do the paper hinges of the doors, lids and tailgate last when they are opened many times?
- Do the inner walls of the wheel arches stay away from the wheels?

### Classic Double-Decker and Little Red Bus, version 1 (designed 2026-12-31, not built yet)

Check when building:

- Classic Double-Decker: does the upper deck slide over the lower walls easily, with 0.6 mm of room on each side?
- Are the pillars between the windows strong enough with their second layer?
- Are the stairs, with steps of 4 mm, still pleasant to fold on 160 g paper?
- Little Red Bus: does the roof stay on as a loose lid?

### Electric Crossover, version 3, and Christmas Crossover, version 1 (designed 2026-12-31, not built yet)

| Feedback on the design of version 2 | Solution in version 3 |
|---|---|
| The glass on top of the car is one piece, but there were blue lines across it. | The glass runs from the windscreen to the tailgate. The folds are marked only at the edges. |
| The wheels and tyres had 12 straight sides. | The tyres are rolled strips between round discs. |

The Christmas Crossover is the same car with other drawings, a tree and two presents. The questions below are for both.

### Electric Crossover, version 2 (designed 2026-12-27, not built yet)

Version 1 was never built. Version 2 has a second layer inside the pillars, and an inner wall in every wheel arch.

Things to check in the first build:
- Do the doors keep their bend at the window line, and do they stay closed?
- Does the second layer make the narrow frame round the door openings (about 5 mm) strong enough before the roof is glued on?
- Can the cabin be pushed into the body from below, past the glue flaps of the wheel arches?
- Do the paper hinges last when the doors are opened many times?
- Are the smallest parts (screen, steering column, mirrors) still pleasant to make on 160 g paper?

### Giant Mining Truck, first version (designed 2026-12-27, not built yet)

Things to check in the first build:
- Can the flaps of the axles be folded open inside the hollow wheels, and do the wheels run straight?
- Mining truck: does the toothpick hold the dump body at 45 degrees, and does the truck stand firmly then? By calculation it does, without clay.
- Mining truck: is the double wall of the dump body stiff enough?

### Nine children's models, version 2 (designed 2026-12-27, not built yet)

Version 1 needed skewers, cardboard, a coin or a split pin. Now they are made of 160 g paper, with only toothpicks or thread where needed. Things to check in the first build:
- Castle, palaces and sledge: is the base with folded edges and two beams stiff enough?
- Minty Roller: do the paper axles turn easily in the square pipes?
- Sunny Gull: does the folded mast stay straight between the sails?
- Red-Nose Plane: does the propeller turn on its short tube?
- Orange Comet Jet and Red-Nose Plane: can children push the flaps of the fin, tree and antlers through the slots?

### Road Bike and Triathlon Bike, first versions (designed 2026-12-26, not built yet)

Things to check in the first build:
- Do the wheels run straight between the legs of the fork and the stays, with only a few millimetres of space?
- Is the hollow frame stiff, and are the narrow bands of the stays (4.5 mm) still pleasant to make?
- Can the flaps of the steerer be folded open under the fork crown? There is little room.
- Does the bike stand safely on its stand, and how much clay does the base need?
- Triathlon Bike: do the aero bars stay firmly in their block?

### Fire Engine, Police Car, Ambulance and Ladder Truck, first versions (designed 2026-12-26, not built yet)

Things to check in the first build:
- Do the wheels run straight when they are glued on the open flaps, and are double wheels strong enough for children?
- Ladder Truck: does the inner ladder slide easily, and do the two stops really catch?
- Ladder Truck: do the toothpicks hold the ladder at 60 degrees and fully out, and how much clay is needed so that it doesn't tip over?

### Nauta, Zip the Helicopter and Attack Helicopter, first versions (designed 2026-12-26, not built yet)

Nauta is an original robot. It uses the lessons from Pip and replaces the thin pegs and double forks of the first adult robot.

Things to check in the first build:
- Nauta: do the holes with snips hold an arm up, and do they wear out? Does it stand well with clay in the boots?
- Nauta: can the flaps be folded open inside the helmet?
- Zip and Attack Helicopter: do the rotors turn freely, and do the blades stay straight?
- Attack Helicopter: does the 5 mm axle of the tail rotor work, with its small flaps? Are the pylons and wheels pleasant to make on 160 g paper?

### Pip the Robot, first version (built, feedback 2026-12-26)

| What happened | What we changed in version 2 |
|---|---|
| Nothing really fixed the two tubes that hold the head, legs and arms, so they fell off easily. | Both tubes have flaps on their ends that fold open like a flower and lock them in place. |
| It was not clear how the neck tube connects to the legs, and why there is a hole in the bottom of the body. | A new hips part. The tube goes through the hips and is glued under them, and the legs are glued over its flaps. |
| The idea that the body can turn separately from the legs was liked. | The body now turns on the hips. The same tube goes up into the head and holds everything together. |
| The end caps of the arms were hard to fix. | The caps are bigger and are glued on the open flaps. |
| The arm tube was too short, so the cap stuck to the arm. | The tube leaves about 2 mm of space on each side. |

Version 2 has not been built yet. Things to check in the next build:
- Do the flaps fold open easily on 160 g paper, and are they strong enough?
- Is there enough room to fold the flaps open inside the head?
- Do the head and the body turn smoothly, and does a raised arm stay up?

### Tricolour Robot, first version (designed 2026-12-26, not built yet)

Things to check in the first build:
- Do the joints hold a pose, or do they get loose after a while?
- Does the big robot stand safely on two feet, also with the rifle up?
- Are the smallest parts (elbow forks, face, crest, thrusters) still pleasant to make on 160 g paper?

### Red Supercar, version 2 (designed 2026-12-26, not built yet)

Version 1 was never built. It was checked against the lessons from the later models, and these joints were changed: axles with flaps that lock inside the wheels, frames with feet through the floor, mirrors fixed through a hole, and a wing held between the layers of the fins.

Things to check in the first build:
- Can the flaps of the axle be folded open inside the 35 mm wheels, and do the wheels run straight?
- Do the six feet of the frames find their slots when the shell is lowered?
- Do the wing and its two inner layers slide between the fins as one piece?

### Yellow Supercar, first version (designed 2026-12-26, not built yet)

It still has the first kind of axle, frames and mirrors.

Things to check in the first build:
- Do the rolled axles really come out at 5 mm, and do the wheels turn freely and run straight?
- Does the shell slide over the chassis easily, and can the flaps in the wheel openings be reached?
- Are the small flaps above the front wheels, and the mirrors, still pleasant to make on 160 g paper?
- Do the two frames keep the body straight?

### Twin-Tail Glider and Jumbo Glider, first versions (designed 2026-12-26, not built yet)

Things to check in the first build:
- Twin-Tail Glider: does the deck close well over the wing roots, and do the fins stand firmly in their slots?
- Twin-Tail Glider: is the 4 mm bend in the tailplane right, or does it climb too much or dive?
- Jumbo Glider: are the small parts (pylons, wing pockets, joiners) still pleasant to make on 80 g paper?
- Both: how much clay was needed, and how far did they fly?

### Double-Deck Glider, first version (built on 80 g paper, feedback 2026-12-26)

Overall: finished, and very interesting to build.

| What happened | What we changed in version 2 |
|---|---|
| Too many places to fold on the body. The folds were skipped, and that was fine. | No folds on the body: it is rolled. |
| The supporting rings had corners, so they didn't fit the round body and were not used. | The rings are gone. Paper joiners with the same shape as the body take their place. |
| Gluing the bands of the body together was difficult. | 6 body parts instead of 11, and 4 joiners that sit inside the joints. Black marks on top show how to line them up. |
| The tail was easy to make, but quite soft on 80 g paper. | Two extra layers inside the tailplane and two inside the fin. |
| The fin was two sheets glued on top of the tail, and not very stable. | The fin goes through a slot in the body and stands on the tailplane with two glued feet. The flaps on the outside are only extra support. |
| The shape of the main wings was fine. | The shape is the same. |
| It was not clear where to attach the wings; it was done by feeling. | The outline of each wing is drawn on the body. A slot and a wing beam put it in the right place. |
| Nothing made the main wings stronger; they were only glued to the soft body. | A 10-layer paper beam goes through the body into both wings, with folded spars inside the wings and double side plates in the body. |
| The nose was difficult to close and needed sticky tape. | The nose is made separately, with its back open, and then slides into the body like a plug. |

Also changed to follow the project rules: no grey board and no tape, one kind of paper (120 g), every part drawn as often as it is needed, and parts packed closely on the pages.

Version 2 has not been built yet. Things to check in the next build:
- Do the joiners slide into the body tubes easily, or are they too tight or too loose?
- Is the 10-layer wing beam stiff enough, and is it easy to cut?
- Does the nose hold without glue during the test flights?
- How much clay was needed, and how far did it fly?
