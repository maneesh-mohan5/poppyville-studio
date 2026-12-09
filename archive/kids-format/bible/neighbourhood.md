# Poppyville Neighbourhood Guide

_Generated from `bible/locations.json` plus this introduction. Edit the JSON, then run
`python -m poppyville render-bible`._

## What Poppyville is

Poppyville is a modern, comfortable and friendly residential neighbourhood. It is neither a rural village nor a crowded
metropolis. Indian and international everyday life sit side by side: family meals, school routines, festivals, grocery
trips, birthday parties and children's games. The goal is a world that feels familiar to children from many backgrounds.

**Rules of the world (from the owner's brief):**

- Everything is grounded in everyday life. No magical kingdom, supernatural powers, fantasy creatures or fantasy settings.
- Do not exaggerate cultural differences or create stereotypes. Variety shows up in food, clothing, festivals and games as
  ordinary parts of life, never as a lesson about "other cultures".
- The house must be instantly recognisable from episode to episode (same colours, same shape, same layout).
- No real brands, real schools or real products appear on screen.
- Adults supervise anything with risk (stove, knives, roads, water, tools); see `bible/child-safety-rules.md`.

## Supporting residents (PROPOSED names, not yet designed or approved by the owner)

| Resident | Where they live in the world |
|---|---|
| Ms. Meera, Sophie's teacher | Classroom |
| Zoya, Sophie's classmate | Classroom, playground |
| Leo's friend (name to be decided by the owner) | Playground, park |
| Auntie Rosa, neighbour and gardener | Neighbours' houses (yellow door, flower balcony) |
| Mr. Tan, neighbour and flute player | Neighbours' houses, park |
| Mr. Dev, grocer | Grocery shop |
| Mrs. Okafor, baker | Bakery |

## Locations

Each location has a stable id (used in scripts and the validator), fixed visual anchors that appear in every shot set
there, and notes. Anchors are copied into animation prompts so the place looks the same every time.

### Family house (exterior) (`house_exterior`, outdoor)

- two-storey cream house with a terracotta-orange sloping roof
- coral-red front door with a small porch and swing seat
- round attic window
- potted tulsi and marigolds beside the steps
- green wooden gate and low white fence
- **Note:** Always the same colours and shape; the single most recognisable set.

### Living room (`living_room`, indoor)

- teal sofa with mustard and coral cushions
- low wooden coffee table
- large window with white curtains
- bookshelf with picture books
- round rug in cream and sky-blue
- **Note:** Toys often spread on the rug.

### Kitchen (`kitchen`, indoor)

- open-plan kitchen with sunny window above the sink
- wooden breakfast table with four chairs and a toddler booster seat
- cream cabinets with sky-blue handles
- fruit basket on the counter
- fridge with children's drawings
- dog bowl and cat bed in one corner
- **Note:** Stove is on the far wall, away from the table; adults only at the stove.

### Children's bedrooms (`children_bedrooms`, indoor)

- Sophie's room: lavender walls, drawing desk, shelf of books
- Leo and Max's shared room: sky-blue walls, toy-vehicle shelf, bunk bed and toddler cot
- night-light shaped like a moon
- **Note:** Two rooms, one location tag.

### Study area (`study_area`, indoor)

- small nook on the landing with a wooden desk
- desk lamp with a yellow shade
- pencil pots and paper stacks
- corkboard with school timetable
- **Note:** Homework and Oliver's/Emma's laptop work.

### Backyard (`backyard`, outdoor)

- small lawn with a wooden fence
- tyre swing on a tree
- washing line
- paddling-pool corner
- back door to the kitchen
- wooden shed with a green door
- **Note:** Pet bath and play area.

### Vegetable and fruit garden (`garden`, outdoor)

- three raised wooden beds with tomato, chilli and coriander
- guava tree and a small lemon tree
- flower border of marigolds and sunflowers
- watering can, trowel and wheelbarrow
- hand-painted plant labels
- **Note:** Borders the backyard.

### School (exterior) (`school`, outdoor)

- friendly low red-and-cream building
- painted rainbow gate
- bicycle stands
- playground behind the fence
- **Note:** Name-free; no real school branding.

### Classroom (`classroom`, indoor)

- colourful alphabet and number frieze
- round tables with small chairs
- reading corner with bean bags
- plant on the windowsill
- whiteboard with simple drawings
- **Note:** Ms. Meera's class.

### Community playground (`playground`, outdoor)

- rubber-matted play area
- slide, swings and a small climbing frame
- sand pit
- benches for parents
- low safe equipment sized for ages 2-8
- **Note:** Always supervised; safe-play behaviour.

### Local grocery shop (`grocery_shop`, indoor)

- small neighbourhood store with wooden shelves
- baskets of rice, lentils, snacks
- weighing scale on the counter
- Mr. Dev behind the counter
- **Note:** No real product brands.

### Bakery (`bakery`, indoor)

- glass counter with breads, buns and cakes
- warm yellow lighting
- chalkboard menu with pictograms
- Mrs. Okafor in a flour-dusted apron
- **Note:** No real brands.

### Fruit and vegetable shop (`fruit_veg_shop`, outdoor)

- open-front stall with colourful crates
- pyramids of oranges and apples
- hand-drawn price tags with pictograms
- striped awning
- **Note:** Good for colours and counting.

### Stationery shop (`stationery_shop`, indoor)

- racks of crayons and notebooks
- jars of pencils
- colourful paper rolls
- small counter bell
- **Note:** Sophie's favourite place.

### Community park (`park`, outdoor)

- wide green lawn
- winding path and wooden bridge over a small pond
- big shady banyan-style tree
- picnic benches
- ducks on the pond
- **Note:** Mr. Tan plays the flute here.

### Neighbours' houses (`neighbours_house`, outdoor)

- Auntie Rosa's house with a yellow door and flower-filled balcony
- Mr. Tan's house with wind chimes
- shared low hedge
- **Note:** Each neighbour's house has its own door colour.

### Streets and sidewalks (`street`, outdoor)

- quiet tree-lined lane
- wide painted sidewalk with a zebra crossing
- small traffic lights
- letterbox and lamp posts
- **Note:** Road-safety stories; adults always hold hands at crossings.

### Birthday and celebration locations (`celebration_venue`, mixed)

- living room or backyard decorated with bunting
- paper lanterns and balloons
- long table with food and a cake
- festival rangoli at the door when relevant
- **Note:** Festival decor is respectful, inclusive and varied.
