# Household organization and inventory rules

**Source:** Current Household_Inventory.xlsx template (read 2026-12-18). The workbook lists 25 categories and no registered bins or inventory lines. Categories, rule descriptions, and examples below are classification guidance; examples are **not** evidence of actual possessions. Do not import personal contents into development fixtures.

## 1. Category taxonomy

Seed these editable categories and retain stable IDs on rename. Use intended purpose, not just object shape or connector.

| Category | Classification rule | Example guidance only |
|---|---|---|
| AUDIO/VISUAL | Sound and picture signals | RCA, optical audio, HDMI, DisplayPort, display adapters, headphones |
| AUTOMOTIVE | Vehicle-specific supplies and accessories | Funnels, tire gauges, car polish, spare bulbs |
| CLEANING | Routine household cleaning | Microfiber cloths, scrub brushes, spray bottles |
| COMPUTER ACCESSORIES | Computing, peripherals and data connections | Keyboards, mice, USB cables, docks, webcams, Ethernet cables |
| CRAFTING & OFFICE SUPPLIES | General craft and office activities | Pens, markers, scissors, paper, staplers, labels |
| ELECTRICAL | Building wiring and electrical installation | Wire, outlets, switches, wire nuts, electrical boxes |
| ELECTRONICS & EMBEDDED | Electronic design, prototyping, programming and testing | STM32 boards, Raspberry Pi, sensors, breadboards, probes, USB-UART adapters |
| GIFT WRAPPING | Decorative gift packaging | Wrapping paper, gift bags, tissue paper, bows, ribbon |
| HAND TOOLS | Manual tools and measuring/layout equipment | Hammers, screwdrivers, woodworking hand tools, levels, tape measures, squares |
| HARDWARE & FASTENERS | Generic fastening and mounting hardware | Screws, bolts, nuts, washers, nails, anchors |
| HOME MAINTENANCE & REPAIR | Supplies and specialty equipment for maintaining the house | Dryer duct pieces, duct cleaning kit, weatherstripping, TV wall mount, caulk |
| HOUSEHOLD SPARE PARTS | Replacement parts retained for specific household equipment | Appliance parts, replacement knobs, equipment-specific hardware |
| MUSIC GEAR | Instrument-specific equipment and accessories | Spare strings, instrument parts, tools, tuners, instrument cables |
| PACKING MATERIALS | Protective packaging and shipping supplies | Bubble wrap, cushioning, anti-static bags, small boxes, padded envelopes |
| PAINT & FINISHING | Surface preparation and appearance restoration | Sandpaper, steel wool, polishing compound, brushes, rollers, buffing pads |
| PLUMBING | Plumbing installation and repair | Fittings, washers, valves, hoses, thread-seal tape |
| POWER | General-purpose power supply, distribution and charging | Extension cords, power strips, IEC cords, power adapters, USB chargers |
| POWER TOOLS | Powered tools and their dedicated accessories | Drills, saws, sanders, bits, blades, tool batteries and chargers |
| R/C CARS | Radio-controlled vehicles and dedicated accessories | Cars, trucks, controllers, parts, wheels, dedicated chargers |
| SEASONAL & HOLIDAY | Seasonal decorations and household items | Holiday decorations, seasonal lights, seasonal tableware |
| SPORTS EQUIPMENT | Sports and exercise accessories | Balls, gloves, bicycle accessories, exercise gear |
| STORAGE & ORGANIZATION | Storage, organizing and furniture-moving accessories | Furniture sliders, hooks, cable organizers, dividers, shelf supports |
| TAPE & ADHESIVES | General-purpose tapes and bonding supplies | Packing tape, duct tape, electrical tape, painter's tape, glue, epoxy, Velcro |
| TRAVEL | Trip-specific accessories | Luggage accessories, travel adapters, TSA locks, travel containers |
| UTILITY & OUTDOOR | General utility and outdoor gear | Rope, paracord, bungee cords, ratchet straps, tarps |

## 2. Classification priorities

For ambiguous electronics/cables, ask what it is used for. In priority order:

1. Electronic design, prototyping, embedded programming, measurement/test → ELECTRONICS & EMBEDDED.
2. General-purpose power/charging/distribution → POWER.
3. Audio/video signals → AUDIO/VISUAL.
4. Computing/data/peripherals → COMPUTER ACCESSORIES.

Special cases:
- General-purpose USB data/charging cables → COMPUTER ACCESSORIES; explicitly power-only cables → POWER.
- Device-specific accessories stay with their device category (R/C charger, instrument cable, power-tool charger).
- Maintenance supplies/specialty equipment → HOME MAINTENANCE & REPAIR; replacement part retained for a particular appliance/device → HOUSEHOLD SPARE PARTS.
- Plumbing thread-seal tape → PLUMBING; general tape → TAPE & ADHESIVES.
- Automotive-specific polish → AUTOMOTIVE.
- The template includes safety warnings about propane cylinders and keeping steel wool away from batteries; preserve warnings as constraints or flag for review against current manufacturer/local safety guidance, not a generic bin recommendation. Do not automatically classify hazardous items into unsafe storage.
- Allow corrections and user-specific overrides with provenance of rule version. If purpose unknown, offer likely alternatives and ask. Recommend without modifying recorded inventory.

## 3. Container ID and locations

Workbook uses identifiers such as B001. Register permanent containers; multiple bins can have the same category. Bin category, container itself, physical location and contents are separate. Example hierarchy (fictional): Home > garage > shelving unit A > B001. Relocating a container moves the resolved path for all contents. Temporary moving boxes use the same physical-location model and stable IDs; packing and destination/disposition are separate states. Tools can be grouped into task-specific bags without conflating category and container, a future useful workflow.

QR labels later: printed text with human-readable bin category and stable code, plus real QR pointing to authenticated route for stable opaque ID. Scanning never grants access; no credentials or sensitive record text encoded. Rename and move preserve ID. Generate real scannable labels and verify on iPhone; physical Cricut compatibility optional.

## 4. Workbook import plan

Workbook sheets:
- **Start Here**: guidance and formulas/counts; not records.
- **Categories**: Category, Classification rule, Example items (not inventory).
- **Bins**: Bin ID, Category, Size, Location, Description / notes, Inventory lines (calculated).
- **Inventory**: Item, Bin ID, Quantity, Notes, Category (automatic), Location (automatic).

Migration:
1. Inspect workbook safely read-only; don't run macros or external links. Apply row/size limits.
2. Stage categories by normalized name; review conflicts and rule versions. Examples must never be inventory. Existing template currently has 25 categories.
3. Stage nonblank bins with unique bin code and category mapping. Free-text location becomes unresolved mapping candidate until explicit path confirmation; do not invent rooms.
4. Stage nonblank item rows, validate bin IDs and quantities, preserve blank quantity as unknown. Computed category/location columns are derived, not authoritative. Duplicate names may be distinct lots; do not merge silently.
5. Show count, errors, proposed creates/merges/duplicates. Approve staged batch explicitly, preserve provenance and transactionality; no partial silent import. Re-import idempotently or warn about duplicates.
6. Export canonical JSON and simple inventory CSV initially; later XLSX compatible with workbook layout if useful.

Do not commit the actual workbook, user exports, or real rows to the repository. Build small synthetic import fixtures and a synthetic blank-template test.
