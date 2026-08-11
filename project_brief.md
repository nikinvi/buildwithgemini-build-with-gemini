# My agent: Seasonal Home Garden & Vegetable Patch Planner

One-liner: A conversational agent that helps beginners transition to growing their own food with a catalog of seasonal crops, companion planting data, and personalized planting schedules.

Tool coverage:
- Memory: Remembers the user's hardiness zone/location, garden layout (raised beds, containers, ground size), sun exposure, and current crops planted.
- Tools: Looks up crop data (sun/water requirements, days to harvest, frost tolerance), checks companion planting compatibility (e.g. tomatoes + basil), and generates planting/harvest schedules.
- Catalog/UI: Collection of vegetable, herb, and fruit crop cards showing planting tips, ideal season, and companion plants.
- Image gen: Generates a visual rendering of a healthy mature crop or garden bed arrangement.
- Sandbox: Runs Python calculations to determine square-foot gardening plant spacing/density and estimated harvest yield.

Core rails (everyone): memory, tools, eval, deploy, frontend
My stretch menu (pick later): A2UI crop catalog cards, AI garden bed image generation, square-foot plant density sandbox calculator.
First eval question: "What vegetables can I plant in April in Hardiness Zone 7 for a 4x8 raised bed with full sun, and what companion herbs should I grow with them?"
